"""Strict request validation shared by all endpoints."""
from __future__ import annotations

import datetime as dt
import re
from typing import Any, Mapping

from .errors import ApiError, invalid, outside_hours

OPEN_MIN = 8 * 60          # default opening time
CLOSE_MIN = 20 * 60        # default closing time
WINDOW_MIN = 6 * 60        # earliest time any room may open
WINDOW_MAX = 22 * 60       # latest time any room may close
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MIN_DURATION = 15
MAX_DURATION = 4 * 60

_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_TIME_RE = re.compile(r"([01][0-9]|2[0-3]):(00|15|30|45)")
_ROOM_ID_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_DIGITS_RE = re.compile(r"[0-9]+")


def parse_date(value: Any, field: str) -> str:
    if not isinstance(value, str) or not _DATE_RE.fullmatch(value):
        raise invalid("Date must be a valid calendar date in YYYY-MM-DD format.", field)
    try:
        d = dt.date.fromisoformat(value)
    except ValueError:
        raise invalid("Date must be a valid calendar date in YYYY-MM-DD format.", field)
    if not 2000 <= d.year <= 2099:
        raise invalid("Date must be in the years 2000 to 2099.", field)
    return value


def parse_time(value: Any, field: str) -> str:
    if not isinstance(value, str) or not _TIME_RE.fullmatch(value):
        raise invalid("Time must use the 24-hour HH:MM format with minutes 00, 15, 30 or 45.", field)
    return value


def minutes(t: str) -> int:
    return int(t[:2]) * 60 + int(t[3:])


def fmt(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def check_interval(start: str, end: str) -> None:
    """start/end are well-formed. Raises invalid_request / outside_opening_hours."""
    s, e = minutes(start), minutes(end)
    if s >= e:
        raise invalid("End time must be after start time.", "end")


def check_hours(start: str, end: str, opening: list[tuple[int, int]] | None = None) -> None:
    """Duration check plus opening check.

    `opening` is the merged list of effective opening intervals (minutes) of the date;
    None means the generic 06:00-22:00 window (availability queries).
    """
    s, e = minutes(start), minutes(end)
    if opening is None:
        if s < WINDOW_MIN:
            raise outside_hours("Times must lie within 06:00 and 22:00.", "start")
        if e > WINDOW_MAX:
            raise outside_hours("Times must lie within 06:00 and 22:00.", "end")
    elif not any(lo <= s and e <= hi for lo, hi in opening):
        raise outside_hours("The room is not open for the whole requested interval on this date.", "start")
    if e - s < MIN_DURATION:
        raise outside_hours("A reservation must last at least 15 minutes.", "end")
    if e - s > MAX_DURATION:
        raise outside_hours("A reservation must last at most 4 hours.", "end")


def parse_int_body(value: Any, field: str, lo: int, hi: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise invalid(f"{field.capitalize()} must be an integer.", field)
    if value < lo or (hi is not None and value > hi):
        rng = f"between {lo} and {hi}" if hi is not None else f"at least {lo}"
        raise invalid(f"{field.capitalize()} must be {rng}.", field)
    return value


def parse_text(value: Any, field: str, max_len: int) -> str:
    if not isinstance(value, str):
        raise invalid(f"{field.capitalize()} must be a string.", field)
    v = value.strip()
    if not 1 <= len(v) <= max_len:
        raise invalid(f"{field.capitalize()} must be between 1 and {max_len} characters.", field)
    return v


def parse_room_id(value: Any, field: str = "id") -> str:
    if (
        not isinstance(value, str)
        or not 2 <= len(value) <= 32
        or not _ROOM_ID_RE.fullmatch(value)
    ):
        raise invalid(
            "Room id must be 2-32 characters: lowercase letters, digits and single hyphens, "
            "starting and ending with a letter or digit.",
            field,
        )
    return value


def check_body(body: Any, allowed: set[str], required: set[str]) -> dict:
    if not isinstance(body, dict):
        raise invalid("The request body must be a JSON object.", None)
    for key in body:
        if key not in allowed:
            raise invalid(f"Unknown field '{key}'.", key)
    for key in sorted(required):
        if key not in body:
            raise invalid(f"Field '{key}' is required.", key)
    return body


def query_params(
    raw: list[tuple[str, str]], allowed: set[str], required: set[str]
) -> dict[str, str]:
    out: dict[str, str] = {}
    for key, value in raw:
        if key not in allowed:
            raise invalid(f"Unknown parameter '{key}'.", key)
        if key in out:
            raise invalid(f"Parameter '{key}' must not be repeated.", key)
        if value == "":
            raise invalid(f"Parameter '{key}' must not be empty.", key)
        out[key] = value
    for key in sorted(required):
        if key not in out:
            raise invalid(f"Parameter '{key}' is required.", key)
    return out


def parse_int_query(value: str, field: str) -> int:
    if not _DIGITS_RE.fullmatch(value) or int(value[:15]) < 1:
        raise invalid(f"{field.capitalize()} must be a positive integer.", field)
    return int(value[:15]) if len(value) <= 15 else 10**15


def parse_intervals(value: Any, field: str) -> list[dict]:
    """Validates one weekday's / exception's list of opening intervals."""
    msg = ("Opening intervals must be a list of {\"start\",\"end\"} objects with HH:MM times between "
           "06:00 and 22:00, sorted by start and not overlapping.")
    if not isinstance(value, list):
        raise invalid(msg, field)
    out: list[dict] = []
    prev_end = WINDOW_MIN
    for item in value:
        if not isinstance(item, dict) or set(item) != {"start", "end"}:
            raise invalid(msg, field)
        a, b = item["start"], item["end"]
        if not isinstance(a, str) or not isinstance(b, str) or not _TIME_RE.fullmatch(a) or not _TIME_RE.fullmatch(b):
            raise invalid(msg, field)
        sm, em = minutes(a), minutes(b)
        if sm >= em or sm < prev_end or em > WINDOW_MAX:
            raise invalid(msg, field)
        prev_end = em
        out.append({"start": a, "end": b})
    return out


def parse_weekly(value: Any) -> dict[str, list[dict]]:
    if not isinstance(value, dict) or set(value) != set(WEEKDAYS):
        raise invalid("The weekly schedule must contain exactly the seven weekdays monday to sunday.", "weekly")
    return {day: parse_intervals(value[day], "weekly") for day in WEEKDAYS}


def merge_intervals(intervals: list[dict]) -> list[tuple[int, int]]:
    """Sorted, touching/overlapping intervals merged, as minute pairs."""
    merged: list[list[int]] = []
    for it in sorted(intervals, key=lambda i: minutes(i["start"])):
        s, e = minutes(it["start"]), minutes(it["end"])
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return [(a, b) for a, b in merged]


def weekday_of(date: str) -> str:
    return WEEKDAYS[dt.date.fromisoformat(date).weekday()]
