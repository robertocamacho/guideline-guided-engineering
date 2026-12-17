"""Strict wire-format validation, kept separate from booking rules."""

import json
import re
from datetime import date
from typing import Annotated, Any, Self

from fastapi import Request
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, field: str | None = None):
        self.status = status
        self.code = code
        self.message = message
        self.field = field


def invalid(field: str | None, message: str = "Please provide a valid value.") -> ApiError:
    return ApiError(422, "invalid_request", message, field)


RoomId = Annotated[str, Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", min_length=2, max_length=32)]
PositiveInt = Annotated[int, Field(ge=1)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class RoomInput(Input):
    id: RoomId
    name: Annotated[str, Field(min_length=1, max_length=80)]
    capacity: Annotated[int, Field(ge=1, le=200)]

    @field_validator("name", mode="before")
    @classmethod
    def trim_name(cls, value: Any) -> Any:
        return value.strip() if isinstance(value, str) else value


class DayInput(Input):
    date: str

    @field_validator("date")
    @classmethod
    def valid_date(cls, value: str) -> str:
        if not re.fullmatch(r"20[0-9]{2}-[0-9]{2}-[0-9]{2}", value):
            raise ValueError("Use an ISO date between 2000 and 2099.")
        date.fromisoformat(value)
        return value


class SearchInput(DayInput):
    start: str
    end: str
    attendees: PositiveInt

    @field_validator("start", "end")
    @classmethod
    def valid_time(cls, value: str) -> str:
        if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):(?:00|15|30|45)", value):
            raise ValueError("Use a 24-hour time in 15-minute steps.")
        return value

    @model_validator(mode="after")
    def ordered(self) -> Self:
        if self.start >= self.end:
            raise invalid("end", "End time must be after start time.")
        return self

    def check_hours(self) -> None:
        duration = minutes(self.end) - minutes(self.start)
        if self.start < "06:00" or self.end > "22:00" or not 15 <= duration <= 240:
            raise ApiError(
                422,
                "outside_opening_hours",
                "Book within opening hours for 15 minutes to 4 hours (06:00–22:00 at most).",
                "end",
            )


class BookingInput(SearchInput):
    room_id: RoomId
    title: Annotated[str, Field(min_length=1, max_length=120)]

    @field_validator("title", mode="before")
    @classmethod
    def trim_title(cls, value: Any) -> Any:
        return value.strip() if isinstance(value, str) else value


class PatchInput(Input):
    room_id: RoomId | None = None
    date: str | None = None
    start: str | None = None
    end: str | None = None
    attendees: PositiveInt | None = None

    @field_validator("room_id", "date", "start", "end", "attendees", mode="before")
    @classmethod
    def not_null(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("A changed field cannot be null.")
        return value

    @field_validator("date")
    @classmethod
    def valid_date(cls, value: str) -> str:
        return DayInput.valid_date(value)

    @field_validator("start", "end")
    @classmethod
    def valid_time(cls, value: str) -> str:
        return SearchInput.valid_time(value)

    @model_validator(mode="after")
    def not_empty(self) -> Self:
        if not self.model_fields_set:
            raise invalid(None, "Provide at least one field to reschedule.")
        return self


class ListInput(DayInput):
    room_id: RoomId | None = None


def minutes(value: str) -> int:
    hour, minute = value.split(":")
    return int(hour) * 60 + int(minute)


def validate[T: Input](model: type[T], values: Any) -> T:
    try:
        return model.model_validate(values)
    except ValidationError as exc:
        error = exc.errors()[0]
        field = str(error["loc"][0]) if error["loc"] else None
        raise invalid(field, f"Invalid or missing {field or 'request body'}.") from exc


def query[T: Input](request: Request, model: type[T]) -> T:
    values: dict[str, Any] = {}
    for key, value in request.query_params.multi_items():
        if key in values or not value:
            raise invalid(key, f"Provide {key} exactly once with a non-empty value.")
        values[key] = value
    if "attendees" in values:
        value = values["attendees"]
        if not re.fullmatch(r"[0-9]+", value):
            raise invalid("attendees", "Attendees must be a positive integer.")
        try:
            values["attendees"] = int(value)
        except ValueError as exc:
            raise invalid("attendees") from exc
    return validate(model, values)


def no_query(request: Request) -> None:
    if request.query_params:
        raise invalid(next(iter(request.query_params)), "This request accepts no query parameters.")


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    values: dict[str, Any] = {}
    for key, value in pairs:
        if key in values:
            raise invalid(key, f"Provide {key} only once.")
        values[key] = value
    return values


def reject_constant(value: str) -> None:
    raise ValueError(f"Invalid JSON constant: {value}")


async def body(
    request: Request, *, optional: bool = False, nested_field: str | None = None
) -> dict[str, Any]:
    no_query(request)
    raw = await request.body()
    if not raw and optional:
        return {}
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
        raise invalid(None, "The request body must be JSON (application/json).")
    try:
        parsed = json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)
    except ApiError as exc:
        if nested_field is not None:
            raise invalid(nested_field, exc.message) from exc
        raise
    except (ValueError, UnicodeDecodeError, RecursionError) as exc:
        raise invalid(None, "The request body must contain valid JSON.") from exc
    if not isinstance(parsed, dict):
        raise invalid(None, "The request body must be a JSON object.")
    return parsed
