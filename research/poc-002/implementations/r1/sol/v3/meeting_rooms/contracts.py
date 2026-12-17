"""Exact API models and office-local calendar rules (no system clock)."""

from datetime import date as calendar_date
from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from meeting_rooms.errors import AppError, invalid


def valid_date(value: str) -> str:
    """Accept real ISO calendar dates in the supported century."""
    calendar_date.fromisoformat(value)
    return value


RoomId = Annotated[
    str,
    StringConstraints(min_length=2, max_length=32, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$"),
]
OfficeDate = Annotated[
    str, StringConstraints(pattern=r"^20[0-9]{2}-[0-9]{2}-[0-9]{2}$"), AfterValidator(valid_date)
]
OfficeTime = Annotated[str, StringConstraints(pattern=r"^(?:[01][0-9]|2[0-3]):(?:00|15|30|45)$")]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Attendees = Annotated[int, Field(strict=True, ge=1)]
ReservationStatus = Literal["active", "cancelled"]


class Contract(BaseModel):
    """Reject coercions and unrecognized fields at the public boundary."""

    model_config = ConfigDict(extra="forbid", strict=True)


class Room(Contract):
    """Registered room; its id and capacity are immutable."""

    id: RoomId
    name: Name
    capacity: Annotated[int, Field(strict=True, ge=1, le=200)]


class DateQuery(Contract):
    """Required office-local date query."""

    date: OfficeDate


class ReservationQuery(DateQuery):
    """Reservation listing filters."""

    room_id: RoomId | None = None


class Availability(DateQuery):
    """A requested interval and minimum capacity."""

    start: OfficeTime
    end: OfficeTime
    attendees: Attendees


class NewReservation(Availability):
    """Client-supplied booking fields."""

    room_id: RoomId
    title: Title


class Reservation(NewReservation):
    """Stored reservation including server-owned identity and status."""

    id: str
    status: ReservationStatus


class EmptyBody(Contract):
    """Cancellation accepts only an empty object, or an absent body."""


class Interval(Contract):
    """A half-open interval, possibly longer than a single booking."""

    start: OfficeTime
    end: OfficeTime


def valid_openings(intervals: list[Interval]) -> list[Interval]:
    """Preserve order and touching boundaries while rejecting overlaps."""
    previous_end = "06:00"
    for interval in intervals:
        if not previous_end <= interval.start < interval.end <= "22:00":
            raise ValueError("Openings must be ordered, non-overlapping and within 06:00–22:00.")
        previous_end = interval.end
    return intervals


OpeningIntervals = Annotated[list[Interval], AfterValidator(valid_openings)]
Weekday = Literal["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
WEEKDAYS: tuple[Weekday, ...] = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)


class WeeklySchedule(Contract):
    """Every weekday is explicit; an empty list means closed."""

    monday: OpeningIntervals
    tuesday: OpeningIntervals
    wednesday: OpeningIntervals
    thursday: OpeningIntervals
    friday: OpeningIntervals
    saturday: OpeningIntervals
    sunday: OpeningIntervals

    def on(self, weekday: Weekday) -> list[Interval]:
        """Return the intervals for a named weekday."""
        return getattr(self, weekday)


class ScheduleBody(Contract):
    """Complete replacement of the weekly document."""

    weekly: WeeklySchedule


class RoomSchedule(ScheduleBody):
    """Weekly response, including defaults for unconfigured rooms."""

    room_id: str


class ExceptionBody(Contract):
    """A replacement opening on one date, including explicit closure."""

    intervals: OpeningIntervals


class CalendarException(ExceptionBody):
    """An office-local date overrides its weekly opening."""

    date: OfficeDate


class RoomExceptions(Contract):
    """Date-sorted overrides for a room."""

    room_id: str
    exceptions: list[CalendarException]


class Reschedule(Contract):
    """Only supplied editable fields replace the existing reservation values."""

    room_id: RoomId | None = None
    date: OfficeDate | None = None
    start: OfficeTime | None = None
    end: OfficeTime | None = None
    attendees: Attendees | None = None

    @field_validator("room_id", "date", "start", "end", "attendees", mode="before")
    @classmethod
    def reject_null(cls, value: object) -> object:
        """Omission retains a value; explicit null is invalid."""
        if value is None:
            raise ValueError("A supplied field cannot be null.")
        return value

    @model_validator(mode="after")
    def require_change(self) -> "Reschedule":
        """Require at least one editable field."""
        if not self.model_fields_set:
            raise ValueError("Supply at least one field.")
        if self.start is not None and self.end is not None and self.start >= self.end:
            raise invalid("end", "End time must be after start time.")
        return self


class Rooms(Contract):
    """Room listing response."""

    rooms: list[Room]


class AvailableRooms(Availability):
    """Availability response echoes the validated request."""

    rooms: list[Room]


class Reservations(Contract):
    """Reservation listing response."""

    reservations: list[Reservation]


class FreeIntervals(DateQuery):
    """Maximal free intervals in chronological order."""

    room_id: str
    intervals: list[Interval]


def validate_interval(request: Availability) -> None:
    """Enforce [start, end), the query window and 15–240 minute duration."""
    if request.start >= request.end:
        raise invalid("end", "End time must be after start time.")
    start = int(request.start[:2]) * 60 + int(request.start[3:])
    end = int(request.end[:2]) * 60 + int(request.end[3:])
    if request.start < "06:00" or request.end > "22:00" or not 15 <= end - start <= 240:
        raise AppError(
            422,
            "outside_opening_hours",
            "Intervals must be within 06:00–22:00 and last 15 minutes to 4 hours.",
            "end",
        )


def merge_intervals(intervals: list[Interval]) -> list[Interval]:
    """Return continuous openings while preserving stored touching intervals."""
    result: list[Interval] = []
    for interval in intervals:
        if result and result[-1].end == interval.start:
            result[-1] = Interval(start=result[-1].start, end=interval.end)
        else:
            result.append(interval)
    return result


def free_intervals(
    reservations: list[Reservation], openings: list[Interval] | None = None
) -> list[Interval]:
    """Subtract active occupancy from continuous openings, without a duration cap."""
    openings = openings if openings is not None else [Interval(start="08:00", end="20:00")]
    occupied = sorted(
        (item for item in reservations if item.status == "active"), key=lambda item: item.start
    )
    result: list[Interval] = []
    for opening in merge_intervals(openings):
        cursor = opening.start
        for reservation in occupied:
            if reservation.end <= cursor or reservation.start >= opening.end:
                continue
            if cursor < reservation.start:
                result.append(Interval(start=cursor, end=reservation.start))
            cursor = min(opening.end, max(cursor, reservation.end))
        if cursor < opening.end:
            result.append(Interval(start=cursor, end=opening.end))
    return result
