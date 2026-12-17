"""Pure validation of request values and the booking rules (no I/O)."""

from __future__ import annotations

import datetime as dt
import re
from collections.abc import Mapping, Sequence
from typing import Any

from .errors import ApiError, invalid

OPENING = 6 * 60
CLOSING = 22 * 60
DEFAULT_OPENING = 8 * 60
DEFAULT_CLOSING = 20 * 60
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
MIN_DURATION = 15
MAX_DURATION = 4 * 60

ROOM_ID_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII)
TIME_RE = re.compile(r"([01]\d|2[0-3]):(00|15|30|45)", re.ASCII)
DIGITS_RE = re.compile(r"[0-9]+", re.ASCII)

MAX_QUERY_INT = 10**18


def parse_date(value: object, field: str) -> str:
    if not isinstance(value, str) or not DATE_RE.fullmatch(value):
        raise invalid(f"'{field}' must be a date in YYYY-MM-DD format.", field)
    try:
        parsed = dt.date.fromisoformat(value)
    except ValueError:
        raise invalid(f"'{field}' is not a valid calendar date.", field) from None
    if not 2000 <= parsed.year <= 2099:
        raise invalid(f"'{field}' must be in the years 2000 to 2099.", field)
    return value


def parse_time(value: object, field: str) -> str:
    if not isinstance(value, str) or not TIME_RE.fullmatch(value):
        raise invalid(
            f"'{field}' must be a time in HH:MM format with minutes 00, 15, 30 or 45.", field
        )
    return value


def minutes(value: str) -> int:
    return int(value[:2]) * 60 + int(value[3:])


def format_minutes(total: int) -> str:
    return f"{total // 60:02d}:{total % 60:02d}"


def parse_interval(start: object, end: object) -> tuple[str, str]:
    s = parse_time(start, "start")
    e = parse_time(end, "end")
    if minutes(s) >= minutes(e):
        raise invalid("'end' must be later than 'start'.", "end")
    return s, e


def check_duration(start: str, end: str) -> None:
    length = minutes(end) - minutes(start)
    if length < MIN_DURATION or length > MAX_DURATION:
        raise ApiError(
            422,
            "outside_opening_hours",
            "A reservation must last between 15 minutes and 4 hours.",
            "end",
        )


def check_query_window(start: str, end: str) -> None:
    """Availability queries: the interval must lie in the 06:00-22:00 window."""
    if minutes(start) < OPENING:
        raise ApiError(422, "outside_opening_hours", "Start is before 06:00.", "start")
    if minutes(end) > CLOSING:
        raise ApiError(422, "outside_opening_hours", "End is after 22:00.", "end")
    check_duration(start, end)


def check_within_opening(start: str, end: str, opening: Sequence[tuple[int, int]]) -> None:
    """The reservation must lie within one merged opening interval of its date."""
    s, e = minutes(start), minutes(end)
    for o_start, o_end in opening:
        if o_start <= s and e <= o_end:
            check_duration(start, end)
            return
    if not any(o_start <= s < o_end for o_start, o_end in opening):
        raise ApiError(
            422,
            "outside_opening_hours",
            "The room is not open at the requested start time on this date.",
            "start",
        )
    raise ApiError(
        422,
        "outside_opening_hours",
        "The room is not open for the whole requested interval on this date.",
        "end",
    )


def merge_intervals(intervals: Sequence[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge sorted intervals that overlap or touch."""
    merged: list[tuple[int, int]] = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _parse_interval_item(item: object, field: str) -> tuple[int, int]:
    if (
        not isinstance(item, dict)
        or set(item) != {"start", "end"}
        or not all(isinstance(v, str) and TIME_RE.fullmatch(v) for v in item.values())
    ):
        raise invalid(
            f"Each interval in '{field}' must be an object with 'start' and 'end' "
            "times in HH:MM format.",
            field,
        )
    s, e = minutes(item["start"]), minutes(item["end"])
    if s >= e:
        raise invalid(f"An interval in '{field}' must start before it ends.", field)
    if s < OPENING or e > CLOSING:
        raise invalid(f"Intervals in '{field}' must lie within 06:00-22:00.", field)
    return s, e


def parse_intervals(value: object, field: str) -> list[dict[str, str]]:
    """A list of non-overlapping opening intervals sorted by start (touching allowed)."""
    if not isinstance(value, list):
        raise invalid(f"'{field}' must be a list of intervals.", field)
    previous_end = -1
    for item in value:
        s, e = _parse_interval_item(item, field)
        if s < previous_end:
            raise invalid(f"Intervals in '{field}' must be sorted and must not overlap.", field)
        previous_end = e
    return [{"start": item["start"], "end": item["end"]} for item in value]


def parse_weekly(value: object) -> dict[str, list[dict[str, str]]]:
    if not isinstance(value, dict):
        raise invalid("'weekly' must be an object with the seven weekdays.", "weekly")
    if set(value) != set(WEEKDAYS):
        raise invalid("'weekly' must contain exactly the weekdays monday to sunday.", "weekly")
    return {day: parse_intervals(value[day], "weekly") for day in WEEKDAYS}


def parse_schedule_body(body: Mapping[str, Any]) -> dict[str, list[dict[str, str]]]:
    require_fields(body, ("weekly",))
    return parse_weekly(body["weekly"])


def parse_exception_body(body: Mapping[str, Any]) -> list[dict[str, str]]:
    require_fields(body, ("intervals",))
    return parse_intervals(body["intervals"], "intervals")


def parse_reservation_patch(body: Mapping[str, Any]) -> dict[str, Any]:
    names = ("room_id", "date", "start", "end", "attendees")
    for key in body:
        if key not in names:
            raise invalid(f"Unknown field '{key}'.", key)
    if not body:
        raise invalid("At least one field to change is required.", None)
    changes: dict[str, Any] = {}
    if "room_id" in body:
        changes["room_id"] = parse_room_id(body["room_id"], "room_id")
    if "date" in body:
        changes["date"] = parse_date(body["date"], "date")
    for key in ("start", "end"):
        if key in body:
            changes[key] = parse_time(body[key], key)
    if "attendees" in body:
        changes["attendees"] = parse_int(body["attendees"], "attendees", 1)
    return changes


def parse_room_id(value: object, field: str) -> str:
    if not isinstance(value, str) or not 2 <= len(value) <= 32 or not ROOM_ID_RE.fullmatch(value):
        raise invalid(
            f"'{field}' must be 2-32 lowercase letters, digits and single hyphens, "
            "starting and ending with a letter or digit.",
            field,
        )
    return value


def parse_text(value: object, field: str, max_len: int) -> str:
    if not isinstance(value, str):
        raise invalid(f"'{field}' must be a string.", field)
    trimmed = value.strip()
    if not 1 <= len(trimmed) <= max_len:
        raise invalid(f"'{field}' must be 1 to {max_len} characters after trimming.", field)
    return trimmed


def parse_int(value: object, field: str, low: int, high: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise invalid(f"'{field}' must be an integer.", field)
    if value < low or (high is not None and value > high):
        bound = f"between {low} and {high}" if high is not None else f"at least {low}"
        raise invalid(f"'{field}' must be {bound}.", field)
    return value


def parse_room(body: Mapping[str, Any]) -> tuple[str, str, int]:
    require_fields(body, ("id", "name", "capacity"))
    room_id = parse_room_id(body["id"], "id")
    name = parse_text(body["name"], "name", 80)
    capacity = parse_int(body["capacity"], "capacity", 1, 200)
    return room_id, name, capacity


def require_fields(body: Mapping[str, Any], names: Sequence[str]) -> None:
    for key in body:
        if key not in names:
            raise invalid(f"Unknown field '{key}'.", key)
    for name in names:
        if name not in body:
            raise invalid(f"Missing field '{name}'.", name)


def parse_reservation(body: Mapping[str, Any]) -> dict[str, Any]:
    names = ("room_id", "date", "start", "end", "title", "attendees")
    require_fields(body, names)
    room_id = parse_room_id(body["room_id"], "room_id")
    date = parse_date(body["date"], "date")
    start, end = parse_interval(body["start"], body["end"])
    title = parse_text(body["title"], "title", 120)
    attendees = parse_int(body["attendees"], "attendees", 1)
    return {
        "room_id": room_id,
        "date": date,
        "start": start,
        "end": end,
        "title": title,
        "attendees": attendees,
    }


def single_query(
    params: Sequence[tuple[str, str]], required: Sequence[str], optional: Sequence[str] = ()
) -> dict[str, str]:
    """Reject unknown, repeated, empty and missing query parameters."""
    result: dict[str, str] = {}
    for key, value in params:
        if key not in required and key not in optional:
            raise invalid(f"Unknown query parameter '{key}'.", key)
        if key in result:
            raise invalid(f"Query parameter '{key}' must not be repeated.", key)
        if value == "":
            raise invalid(f"Query parameter '{key}' must not be empty.", key)
        result[key] = value
    for key in required:
        if key not in result:
            raise invalid(f"Missing query parameter '{key}'.", key)
    return result


def parse_query_attendees(value: str) -> int:
    digits = value.lstrip("0") if DIGITS_RE.fullmatch(value) else ""
    if not digits:
        raise invalid("'attendees' must be a positive integer.", "attendees")
    return int(digits) if len(digits) <= 18 else MAX_QUERY_INT
