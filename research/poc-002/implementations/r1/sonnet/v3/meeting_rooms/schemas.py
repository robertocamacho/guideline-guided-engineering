"""HTTP exchange contract: the exact JSON shapes of responses and errors."""

from datetime import date

from pydantic import BaseModel, ConfigDict

from meeting_rooms import domain
from meeting_rooms.domain import (
    AvailabilityQuery,
    Interval,
    Opening,
    Reservation,
    Room,
    RoomCalendar,
    Weekday,
)


class _Response(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class RoomBody(_Response):
    id: str
    name: str
    capacity: int


class RoomsBody(_Response):
    rooms: list[RoomBody]


class ReservationBody(_Response):
    id: str
    room_id: str
    date: str
    start: str
    end: str
    title: str
    attendees: int
    status: str


class ReservationsBody(_Response):
    reservations: list[ReservationBody]


class AvailabilityBody(_Response):
    date: str
    start: str
    end: str
    attendees: int
    rooms: list[RoomBody]


class IntervalBody(_Response):
    start: str
    end: str


class FreeIntervalsBody(_Response):
    room_id: str
    date: str
    intervals: list[IntervalBody]


class ScheduleBody(_Response):
    room_id: str
    weekly: dict[str, list[IntervalBody]]


class ExceptionBody(_Response):
    date: str
    intervals: list[IntervalBody]


class ExceptionsBody(_Response):
    room_id: str
    exceptions: list[ExceptionBody]


class ErrorDetail(_Response):
    code: str
    message: str
    field: str | None


class ErrorBody(_Response):
    error: ErrorDetail


def room_body(room: Room) -> RoomBody:
    return RoomBody(id=room.id, name=room.name, capacity=room.capacity)


def reservation_body(reservation: Reservation) -> ReservationBody:
    return ReservationBody(
        id=reservation.id,
        room_id=reservation.room_id,
        date=reservation.day.isoformat(),
        start=domain.format_clock(reservation.interval.start),
        end=domain.format_clock(reservation.interval.end),
        title=reservation.title,
        attendees=reservation.attendees,
        status=reservation.status.value,
    )


def availability_body(query: AvailabilityQuery, rooms: list[Room]) -> AvailabilityBody:
    return AvailabilityBody(
        date=query.day.isoformat(),
        start=domain.format_clock(query.interval.start),
        end=domain.format_clock(query.interval.end),
        attendees=query.attendees,
        rooms=[room_body(room) for room in rooms],
    )


def interval_body(interval: Interval) -> IntervalBody:
    return IntervalBody(
        start=domain.format_clock(interval.start), end=domain.format_clock(interval.end)
    )


def schedule_body(room_id: str, calendar: RoomCalendar) -> ScheduleBody:
    return ScheduleBody(
        room_id=room_id,
        weekly={
            weekday.value: [interval_body(i) for i in calendar.weekly[weekday]]
            for weekday in Weekday
        },
    )


def exception_body(day: date, opening: Opening) -> ExceptionBody:
    return ExceptionBody(date=day.isoformat(), intervals=[interval_body(i) for i in opening])


def exceptions_body(room_id: str, calendar: RoomCalendar) -> ExceptionsBody:
    return ExceptionsBody(
        room_id=room_id,
        exceptions=[
            exception_body(day, calendar.exceptions[day]) for day in sorted(calendar.exceptions)
        ],
    )
