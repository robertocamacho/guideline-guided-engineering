"""Reservation domain: vocabulary, value formats and business rules.

Times of day are whole minutes since midnight in the office's local time (America/Lima, no
daylight saving), so no rule here depends on the machine clock or time zone. Intervals are
half-open: `Interval(start, end)` occupies `[start, end)`.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import date
from enum import StrEnum

from meeting_rooms.errors import AppError, ErrorCode

DEFAULT_OPENING_MINUTE = 8 * 60
DEFAULT_CLOSING_MINUTE = 20 * 60
# Every opening interval of a schedule or exception, and every availability query, lies in here.
EARLIEST_MINUTE = 6 * 60
LATEST_MINUTE = 22 * 60
MIN_DURATION_MINUTES = 15
MAX_DURATION_MINUTES = 4 * 60

MIN_CAPACITY = 1
MAX_CAPACITY = 200
MAX_ROOM_NAME_LENGTH = 80
MAX_TITLE_LENGTH = 120
MIN_YEAR = 2000
MAX_YEAR = 2099

ROOM_ID_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
ROOM_ID_MIN_LENGTH = 2
ROOM_ID_MAX_LENGTH = 32
_DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_CLOCK_PATTERN = re.compile(r"([01][0-9]|2[0-3]):(00|15|30|45)")


class ReservationStatus(StrEnum):
    """Lifecycle of a reservation; only `ACTIVE` reservations block a room."""

    ACTIVE = "active"
    CANCELLED = "cancelled"


@dataclass(frozen=True, order=True)
class Interval:
    """Half-open time range `[start, end)` within one day, in minutes since midnight."""

    start: int
    end: int

    @property
    def duration(self) -> int:
        """Length in minutes."""
        return self.end - self.start

    def overlaps(self, other: "Interval") -> bool:
        """Report overlap; this is the single definition (touching intervals do not overlap)."""
        return self.start < other.end and other.start < self.end


class Weekday(StrEnum):
    """Day of the week, in the order of `date.weekday()` (Monday first)."""

    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"
    THURSDAY = "thursday"
    FRIDAY = "friday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"

    @classmethod
    def of(cls, day: date) -> "Weekday":
        """The weekday of a calendar date (the date is already office-local)."""
        return list(cls)[day.weekday()]


Opening = tuple[Interval, ...]
"""Opening intervals of one date: sorted by start, non-overlapping; touching ones are allowed."""

DEFAULT_OPENING: Opening = (Interval(DEFAULT_OPENING_MINUTE, DEFAULT_CLOSING_MINUTE),)


@dataclass(frozen=True)
class RoomCalendar:
    """When a room is open: a weekly schedule overridden on single dates by exceptions.

    An exception replaces the weekly opening of its date entirely; an empty opening closes the
    room for the whole date. This is the single definition of a room's effective opening.
    """

    weekly: Mapping[Weekday, Opening]
    exceptions: Mapping[date, Opening]

    @classmethod
    def default(cls) -> "RoomCalendar":
        """The calendar of a room without configuration: 08:00-20:00 every day, no exceptions."""
        return cls(weekly=dict.fromkeys(Weekday, DEFAULT_OPENING), exceptions={})

    def opening_on(self, day: date) -> Opening:
        """The effective opening intervals on `day`."""
        exception = self.exceptions.get(day)
        return self.weekly[Weekday.of(day)] if exception is None else exception

    def with_weekly(self, weekly: Mapping[Weekday, Opening]) -> "RoomCalendar":
        """A copy with another weekly schedule."""
        return replace(self, weekly=weekly)

    def with_exception(self, day: date, opening: Opening) -> "RoomCalendar":
        """A copy in which `day` is overridden by `opening`."""
        return replace(self, exceptions={**self.exceptions, day: opening})

    def without_exception(self, day: date) -> "RoomCalendar":
        """A copy in which `day` follows the weekly schedule again."""
        return replace(self, exceptions={d: o for d, o in self.exceptions.items() if d != day})


@dataclass(frozen=True)
class Room:
    """A bookable room; ids are unique and rooms are never edited or deleted."""

    id: str
    name: str
    capacity: int


@dataclass(frozen=True)
class NewReservation:
    """A validated request to book a room; the server assigns the id and status."""

    room_id: str
    day: date
    interval: Interval
    title: str
    attendees: int


@dataclass(frozen=True)
class ReservationChanges:
    """The fields of a reservation to change; `None` keeps the current value."""

    room_id: str | None = None
    day: date | None = None
    start: int | None = None
    end: int | None = None
    attendees: int | None = None


@dataclass(frozen=True)
class Reservation:
    """A stored reservation; `day` is the office-local date, `interval` lies within that day."""

    id: str
    room_id: str
    day: date
    interval: Interval
    title: str
    attendees: int
    status: ReservationStatus


@dataclass(frozen=True)
class AvailabilityQuery:
    """Which rooms can host `attendees` people during `interval` on `day`."""

    day: date
    interval: Interval
    attendees: int


def parse_date(text: str) -> date:
    """Parse `YYYY-MM-DD` (a real calendar date in 2000-2099); raise `ValueError` otherwise."""
    if _DATE_PATTERN.fullmatch(text) is None:
        raise ValueError(text)
    parsed = date.fromisoformat(text)
    if not MIN_YEAR <= parsed.year <= MAX_YEAR:
        raise ValueError(text)
    return parsed


def parse_clock(text: str) -> int:
    """Parse `HH:MM` on a quarter-hour into minutes since midnight; raise `ValueError` otherwise."""
    match = _CLOCK_PATTERN.fullmatch(text)
    if match is None:
        raise ValueError(text)
    return int(match.group(1)) * 60 + int(match.group(2))


def format_clock(minutes: int) -> str:
    """Format minutes since midnight as `HH:MM`."""
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def continuous_opening(opening: Opening) -> list[Interval]:
    """Opening intervals with touching ones joined, so each result is one continuous opening."""
    joined: list[Interval] = []
    for interval in sorted(opening):
        if joined and interval.start <= joined[-1].end:
            joined[-1] = Interval(joined[-1].start, max(joined[-1].end, interval.end))
        else:
            joined.append(interval)
    return joined


def fits_opening(interval: Interval, opening: Opening) -> bool:
    """Report whether `interval` lies within the opening (it may span touching intervals)."""
    return any(
        block.start <= interval.start and interval.end <= block.end
        for block in continuous_opening(opening)
    )


def _describe_opening(opening: Opening) -> str:
    if not opening:
        return "The room is closed on that date."
    hours = ", ".join(f"{format_clock(i.start)}-{format_clock(i.end)}" for i in opening)
    return f"The room is open {hours} on that date."


def check_duration(interval: Interval) -> None:
    """Enforce the 15 minute to 4 hour duration."""
    if not MIN_DURATION_MINUTES <= interval.duration <= MAX_DURATION_MINUTES:
        raise AppError(
            ErrorCode.OUTSIDE_OPENING_HOURS,
            "A reservation must last between 15 minutes and 4 hours.",
            "end",
        )


def check_bookable(interval: Interval, opening: Opening) -> None:
    """Enforce the room's opening on the date and the duration rules for a reservation."""
    if not fits_opening(interval, opening):
        starts_inside = fits_opening(Interval(interval.start, interval.start + 1), opening)
        raise AppError(
            ErrorCode.OUTSIDE_OPENING_HOURS,
            f"The requested time is not within the opening hours. {_describe_opening(opening)}",
            "end" if starts_inside else "start",
        )
    check_duration(interval)


def check_query_window(interval: Interval) -> None:
    """Enforce for an availability query the 06:00-22:00 window and the duration rules."""
    if interval.start < EARLIEST_MINUTE:
        raise AppError(
            ErrorCode.OUTSIDE_OPENING_HOURS,
            "Rooms are never open before 06:00; the start time is earlier than that.",
            "start",
        )
    if interval.end > LATEST_MINUTE:
        raise AppError(
            ErrorCode.OUTSIDE_OPENING_HOURS,
            "Rooms are never open after 22:00; the end time is later than that.",
            "end",
        )
    check_duration(interval)


def check_capacity(room: Room, attendees: int) -> None:
    """Reject more attendees than the room holds."""
    if attendees > room.capacity:
        raise AppError(
            ErrorCode.CAPACITY_EXCEEDED,
            f"The room {room.name} holds at most {room.capacity} attendees.",
            "attendees",
        )


def is_free(interval: Interval, active: list[Interval]) -> bool:
    """Report whether no active reservation of the room overlaps `interval`."""
    return not any(interval.overlaps(booked) for booked in active)


def free_intervals(opening: Opening, active: list[Interval]) -> list[Interval]:
    """Maximal free gaps inside the opening, chronological, adjacent free time merged."""
    gaps: list[Interval] = []
    for block in continuous_opening(opening):
        cursor = block.start
        for booked in sorted(active):
            if booked.end <= cursor or booked.start >= block.end:
                continue
            if booked.start > cursor:
                gaps.append(Interval(cursor, booked.start))
            cursor = max(cursor, booked.end)
        if cursor < block.end:
            gaps.append(Interval(cursor, block.end))
    return gaps
