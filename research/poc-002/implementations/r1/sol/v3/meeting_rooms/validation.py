"""HTTP boundary parsers, including duplicate-field detection before coercion."""

import json
import re
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from fastapi import Request
from pydantic import BaseModel, ValidationError

from meeting_rooms.errors import invalid


def validated[Model: BaseModel](model: type[Model], value: object) -> Model:
    """Translate model failures into the common exact error shape."""
    try:
        return model.model_validate(value)
    except ValidationError as exc:
        first = exc.errors()[0]
        location = first["loc"]
        field = str(location[0]) if location else None
        raise invalid(field, "Please check the request field and its format.") from exc


@dataclass
class JsonObject:
    """Preserve JSON key pairs until the owning top-level field is known."""

    pairs: list[tuple[str, object]]


def unique_value(value: object, field: str | None = None) -> object:
    """Reject repeated keys, reporting the owning request field for nested data."""
    if isinstance(value, list):
        return [unique_value(item, field) for item in value]
    if not isinstance(value, JsonObject):
        return value
    result: dict[str, object] = {}
    for key, nested in value.pairs:
        if key in result:
            raise invalid(field or key, "A request field must occur only once.")
        result[key] = unique_value(nested, field or key)
    return result


def body[Model: BaseModel](
    model: type[Model], *, optional: bool = False
) -> Callable[[Request], Awaitable[Model]]:
    """Build a typed JSON dependency with exact keys and strict field types."""

    async def parse(request: Request) -> Model:
        raw = await request.body()
        if not raw and optional:
            return validated(model, {})
        if (
            request.headers.get("content-type", "").split(";")[0].strip().lower()
            != "application/json"
        ):
            raise invalid(None, "The request body must use application/json.")
        try:
            value = unique_value(json.loads(raw, object_pairs_hook=JsonObject))
        except (ValueError, UnicodeDecodeError, RecursionError) as exc:
            raise invalid(None, "The request body must be valid JSON.") from exc
        return validated(model, value)

    return parse


def query[Model: BaseModel](model: type[Model]) -> Callable[[Request], Model]:
    """Require exact query keys, accepting decimal integers only for attendees."""

    def parse(request: Request) -> Model:
        values: dict[str, object] = {}
        for key, value in request.query_params.multi_items():
            if key not in model.model_fields or key in values or not value:
                raise invalid(key, "Query parameters must be recognized, nonempty and occur once.")
            values[key] = value
        attendees = values.get("attendees")
        if isinstance(attendees, str):
            if not re.fullmatch(r"[0-9]+", attendees):
                raise invalid("attendees", "Attendees must be a positive integer.")
            try:
                values["attendees"] = int(attendees)
            except ValueError as exc:
                raise invalid(
                    "attendees", "The integer exceeds the JSON parser's numeric range."
                ) from exc
        return validated(model, values)

    return parse
