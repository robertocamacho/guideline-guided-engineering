"""Weekly opening validation and interval operations in office-local time."""

import re
from typing import Any

from pydantic import field_validator

from backend.validation import Input, invalid

WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
type Intervals = list[dict[str, str]]
type Weekly = dict[str, Intervals]


def default_weekly() -> Weekly:
    return {day: [{"start": "08:00", "end": "20:00"}] for day in WEEKDAYS}


def validate_intervals(value: Any, field: str) -> Intervals:
    if not isinstance(value, list):
        raise invalid(field, "Opening intervals must be a list.")
    previous_end = "06:00"
    for interval in value:
        if not isinstance(interval, dict) or set(interval) != {"start", "end"}:
            raise invalid(field, "Each opening interval needs exactly a start and end.")
        for time in interval.values():
            if not isinstance(time, str) or not re.fullmatch(
                r"(?:[01][0-9]|2[0-3]):(?:00|15|30|45)", time
            ):
                raise invalid(field, "Opening times must use HH:MM in 15-minute steps.")
        start, end = interval["start"], interval["end"]
        if not previous_end <= start < end <= "22:00":
            raise invalid(
                field, "Opening intervals must be ordered, without overlap, within 06:00–22:00."
            )
        previous_end = end
    return value


def validate_weekly(value: Any) -> Weekly:
    if not isinstance(value, dict) or set(value) != set(WEEKDAYS):
        raise invalid(
            "weekly", "A weekly schedule must contain all seven weekdays and nothing else."
        )
    return {day: validate_intervals(value[day], "weekly") for day in WEEKDAYS}


def merged(intervals: Intervals) -> Intervals:
    result: Intervals = []
    for interval in intervals:
        if result and result[-1]["end"] == interval["start"]:
            result[-1]["end"] = interval["end"]
        else:
            result.append(dict(interval))
    return result


def contains(intervals: Intervals, start: str, end: str) -> bool:
    return any(item["start"] <= start and end <= item["end"] for item in merged(intervals))


class ScheduleInput(Input):
    weekly: Weekly

    @field_validator("weekly", mode="before")
    @classmethod
    def valid_weekly(cls, value: Any) -> Weekly:
        return validate_weekly(value)


class ExceptionInput(Input):
    intervals: Intervals

    @field_validator("intervals", mode="before")
    @classmethod
    def valid_intervals(cls, value: Any) -> Intervals:
        return validate_intervals(value, "intervals")
