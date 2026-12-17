"""Request validation at the API boundary.

Turns raw query strings and JSON bodies into typed commands, or raises `AppError` with code
`invalid_request` naming the offending field. Nothing here touches persistence. Rules enforced:

- query parameters: exact set, none missing, repeated, empty or unknown;
- JSON bodies: one object, no duplicate or unknown fields, strict types (a boolean or a float is
  not an integer);
- formats: dates `YYYY-MM-DD` (2000-2099), times `HH:MM` on a quarter hour, `start` before `end`,
  room ids, trimmed names and titles within their length limits, integer ranges;
- opening intervals of schedules and exceptions: `HH:MM` pairs inside 06:00-22:00, ordered by
  start, not overlapping (touching is allowed).
"""

import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from typing import NoReturn

from meeting_rooms import domain
from meeting_rooms.domain import (
    AvailabilityQuery,
    Interval,
    NewReservation,
    Opening,
    ReservationChanges,
    Room,
    Weekday,
)
from meeting_rooms.errors import AppError, ErrorCode

# Digits accepted for the `attendees` query parameter; larger numbers are out of range.
MAX_QUERY_INTEGER_DIGITS = 9

JsonObject = dict[str, object]


@dataclass(frozen=True)
class ReservationsQuery:
    """Parsed `GET /api/reservations` query: one date, optionally one room."""

    day: date
    room_id: str | None


def _reject(message: str, field: str | None) -> NoReturn:
    raise AppError(ErrorCode.INVALID_REQUEST, message, field)


# --- query strings -------------------------------------------------------------------------


def _read_query(
    pairs: Sequence[tuple[str, str]], required: Sequence[str], optional: Sequence[str] = ()
) -> dict[str, str]:
    values: dict[str, str] = {}
    for name, value in pairs:
        if name not in required and name not in optional:
            _reject(f"Unknown query parameter '{name}'.", name)
        if name in values:
            _reject(f"Query parameter '{name}' must not be repeated.", name)
        if value == "":
            _reject(f"Query parameter '{name}' must not be empty.", name)
        values[name] = value
    for name in required:
        if name not in values:
            _reject(f"Query parameter '{name}' is required.", name)
    return values


def _date_text(text: str, field: str) -> date:
    try:
        return domain.parse_date(text)
    except ValueError:
        _reject(f"'{field}' must be a date as YYYY-MM-DD between 2000 and 2099.", field)


def _clock_text(text: str, field: str) -> int:
    try:
        return domain.parse_clock(text)
    except ValueError:
        _reject(f"'{field}' must be a time as HH:MM on a quarter hour (00, 15, 30, 45).", field)


def _interval(start: str, end: str) -> Interval:
    start_minute = _clock_text(start, "start")
    end_minute = _clock_text(end, "end")
    if start_minute >= end_minute:
        _reject("'end' must be later than 'start'.", "end")
    return Interval(start_minute, end_minute)


def parse_availability_query(pairs: Sequence[tuple[str, str]]) -> AvailabilityQuery:
    """Validate `date`, `start`, `end` and `attendees` of an availability request."""
    values = _read_query(pairs, ("date", "start", "end", "attendees"))
    attendees_text = values["attendees"]
    if (
        not attendees_text.isascii()
        or not attendees_text.isdigit()
        or len(attendees_text) > MAX_QUERY_INTEGER_DIGITS
        or int(attendees_text) < 1
    ):
        _reject("'attendees' must be a whole number of at least 1.", "attendees")
    return AvailabilityQuery(
        day=_date_text(values["date"], "date"),
        interval=_interval(values["start"], values["end"]),
        attendees=int(attendees_text),
    )


def parse_day_query(pairs: Sequence[tuple[str, str]]) -> date:
    """Validate a query string consisting of exactly one `date`."""
    return _date_text(_read_query(pairs, ("date",))["date"], "date")


def parse_reservations_query(pairs: Sequence[tuple[str, str]]) -> ReservationsQuery:
    """Validate `date` and the optional `room_id` of a reservation listing."""
    values = _read_query(pairs, ("date",), ("room_id",))
    return ReservationsQuery(_date_text(values["date"], "date"), values.get("room_id"))


# --- JSON bodies ---------------------------------------------------------------------------


def _object_from_pairs(pairs: list[tuple[str, object]]) -> JsonObject:
    result: JsonObject = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key}")
        result[key] = value
    return result


def _reject_constant(name: str) -> NoReturn:
    raise ValueError(name)


def _read_object(raw: bytes) -> JsonObject:
    try:
        parsed = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_object_from_pairs,
            parse_constant=_reject_constant,
        )
    except ValueError:  # includes UnicodeDecodeError and json.JSONDecodeError
        _reject("The request body is not valid JSON.", None)
    if not isinstance(parsed, dict):
        _reject("The request body must be a JSON object.", None)
    return parsed


def _check_fields(body: JsonObject, required: Sequence[str]) -> None:
    for name in body:
        if name not in required:
            _reject(f"Unknown field '{name}'.", name)
    for name in required:
        if name not in body:
            _reject(f"Field '{name}' is required.", name)


def _integer(body: JsonObject, field: str, minimum: int, maximum: int | None = None) -> int:
    value = body[field]
    if isinstance(value, bool) or not isinstance(value, int):
        _reject(f"'{field}' must be a whole number.", field)
    if value < minimum or (maximum is not None and value > maximum):
        bound = f"at least {minimum}" if maximum is None else f"between {minimum} and {maximum}"
        _reject(f"'{field}' must be {bound}.", field)
    return value


def _trimmed_text(body: JsonObject, field: str, max_length: int) -> str:
    value = body[field]
    if not isinstance(value, str):
        _reject(f"'{field}' must be a string.", field)
    trimmed = value.strip()
    if not 1 <= len(trimmed) <= max_length:
        _reject(f"'{field}' must have 1 to {max_length} characters after trimming.", field)
    return trimmed


def _text(body: JsonObject, field: str) -> str:
    value = body[field]
    if not isinstance(value, str) or value == "":
        _reject(f"'{field}' must be a non-empty string.", field)
    return value


def parse_new_room(raw: bytes) -> Room:
    """Validate the body of a room registration; the name is returned trimmed."""
    body = _read_object(raw)
    _check_fields(body, ("id", "name", "capacity"))
    room_id = _text(body, "id")
    if (
        not domain.ROOM_ID_MIN_LENGTH <= len(room_id) <= domain.ROOM_ID_MAX_LENGTH
        or domain.ROOM_ID_PATTERN.fullmatch(room_id) is None
    ):
        _reject(
            "'id' must be 2 to 32 lowercase letters, digits and single hyphens, "
            "starting and ending with a letter or digit.",
            "id",
        )
    return Room(
        id=room_id,
        name=_trimmed_text(body, "name", domain.MAX_ROOM_NAME_LENGTH),
        capacity=_integer(body, "capacity", domain.MIN_CAPACITY, domain.MAX_CAPACITY),
    )


def parse_new_reservation(raw: bytes) -> NewReservation:
    """Validate the body of a booking request; the title is returned trimmed."""
    body = _read_object(raw)
    _check_fields(body, ("room_id", "date", "start", "end", "title", "attendees"))
    room_id = _text(body, "room_id")
    day = _date_text(_text(body, "date"), "date")
    interval = _interval(_text(body, "start"), _text(body, "end"))
    return NewReservation(
        room_id=room_id,
        day=day,
        interval=interval,
        title=_trimmed_text(body, "title", domain.MAX_TITLE_LENGTH),
        attendees=_integer(body, "attendees", 1),
    )


def check_cancel_body(raw: bytes) -> None:
    """Accept an empty body or `{}` for a cancellation; anything else is invalid."""
    if raw.strip() == b"":
        return
    _check_fields(_read_object(raw), ())


def parse_reservation_changes(raw: bytes) -> ReservationChanges:
    """Validate a rescheduling body: one or more of the five changeable fields."""
    body = _read_object(raw)
    allowed = ("room_id", "date", "start", "end", "attendees")
    for name in body:
        if name not in allowed:
            _reject(f"Unknown field '{name}'.", name)
    if not body:
        _reject("At least one of room_id, date, start, end, attendees is required.", None)
    start = _clock_text(_text(body, "start"), "start") if "start" in body else None
    end = _clock_text(_text(body, "end"), "end") if "end" in body else None
    if start is not None and end is not None and start >= end:
        _reject("'end' must be later than 'start'.", "end")
    return ReservationChanges(
        room_id=_text(body, "room_id") if "room_id" in body else None,
        day=_date_text(_text(body, "date"), "date") if "date" in body else None,
        start=start,
        end=end,
        attendees=_integer(body, "attendees", 1) if "attendees" in body else None,
    )


# --- opening hours -------------------------------------------------------------------------


def _opening_interval(item: object, field: str) -> Interval:
    if not isinstance(item, dict) or set(item) != {"start", "end"}:
        _reject(f"Each interval of '{field}' must be an object with 'start' and 'end'.", field)
    start, end = item["start"], item["end"]
    if not isinstance(start, str) or not isinstance(end, str):
        _reject(f"Interval times of '{field}' must be strings as HH:MM.", field)
    try:
        interval = Interval(domain.parse_clock(start), domain.parse_clock(end))
    except ValueError:
        _reject(f"Interval times of '{field}' must be HH:MM on a quarter hour.", field)
    if interval.start >= interval.end:
        _reject(f"An interval of '{field}' must end later than it starts.", field)
    if interval.start < domain.EARLIEST_MINUTE or interval.end > domain.LATEST_MINUTE:
        _reject(f"Intervals of '{field}' must lie within 06:00-22:00.", field)
    return interval


def _opening(value: object, field: str) -> Opening:
    if not isinstance(value, list):
        _reject(f"'{field}' must be a list of opening intervals.", field)
    intervals = tuple(_opening_interval(item, field) for item in value)
    for previous, current in zip(intervals, intervals[1:], strict=False):
        if current.start < previous.end:
            _reject(f"Intervals of '{field}' must be ordered by start and not overlap.", field)
    return intervals


def parse_weekly_schedule(raw: bytes) -> dict[Weekday, Opening]:
    """Validate `{"weekly": {...}}`: exactly the seven weekdays, each a valid opening."""
    body = _read_object(raw)
    _check_fields(body, ("weekly",))
    weekly = body["weekly"]
    if not isinstance(weekly, dict):
        _reject("'weekly' must be an object with the seven weekdays.", "weekly")
    names = {weekday.value for weekday in Weekday}
    if set(weekly) != names:
        _reject("'weekly' must contain exactly monday to sunday.", "weekly")
    return {weekday: _opening(weekly[weekday.value], "weekly") for weekday in Weekday}


def parse_exception_opening(raw: bytes) -> Opening:
    """Validate `{"intervals": [...]}`; an empty list closes the room for the date."""
    body = _read_object(raw)
    _check_fields(body, ("intervals",))
    return _opening(body["intervals"], "intervals")


def parse_exception_date(text: str) -> date:
    """Validate the `{date}` path segment of an exception."""
    return _date_text(text, "date")
