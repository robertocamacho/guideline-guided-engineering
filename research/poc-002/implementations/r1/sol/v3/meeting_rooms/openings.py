"""Office-local opening rules independent of persistence and HTTP."""

from datetime import date as calendar_date

from meeting_rooms.contracts import (
    WEEKDAYS,
    CalendarException,
    Interval,
    WeeklySchedule,
    merge_intervals,
)


def default_schedule() -> WeeklySchedule:
    """Unconfigured rooms open daily from 08:00 to 20:00."""
    return WeeklySchedule.model_validate(
        {day: [{"start": "08:00", "end": "20:00"}] for day in WEEKDAYS}
    )


def effective_opening(
    weekly: WeeklySchedule, date: str, exception: CalendarException | None
) -> list[Interval]:
    """Apply an explicit exception, even closure, before the weekly opening."""
    intervals = (
        exception.intervals
        if exception is not None
        else weekly.on(WEEKDAYS[calendar_date.fromisoformat(date).weekday()])
    )
    return merge_intervals(intervals)


def is_open(openings: list[Interval], start: str, end: str) -> bool:
    """Require the entire half-open interval to fit one continuous opening."""
    return any(interval.start <= start and end <= interval.end for interval in openings)
