"""Use cases of the reservation application.

Each method is one unit of work: it validates domain rules against current data and persists the
outcome inside a single transaction, so a rejected request changes nothing and concurrent
requests cannot create overlapping active reservations.
"""

from collections.abc import Mapping
from dataclasses import replace
from datetime import date

from meeting_rooms import domain
from meeting_rooms.domain import (
    AvailabilityQuery,
    Interval,
    NewReservation,
    Opening,
    Reservation,
    ReservationChanges,
    ReservationStatus,
    Room,
    RoomCalendar,
    Weekday,
)
from meeting_rooms.errors import AppError, ErrorCode
from meeting_rooms.repository import Database, Store


def _room_or_error(store: Store, room_id: str, field: str | None) -> Room:
    room = store.find_room(room_id)
    if room is None:
        raise AppError(ErrorCode.ROOM_NOT_FOUND, f"There is no room with id '{room_id}'.", field)
    return room


def _reservation_or_error(store: Store, reservation_id: str) -> Reservation:
    reservation = store.find_reservation(reservation_id)
    if reservation is None:
        raise AppError(
            ErrorCode.RESERVATION_NOT_FOUND, f"There is no reservation '{reservation_id}'."
        )
    return reservation


def _ensure_bookings_stay_open(store: Store, room: Room, calendar: RoomCalendar) -> None:
    """Reject a calendar under which an active reservation of the room would be outside opening."""
    for day, interval in store.active_bookings_of_room(room.id):
        if not domain.fits_opening(interval, calendar.opening_on(day)):
            raise AppError(
                ErrorCode.OPENING_CONFLICT,
                f"The change would leave an active reservation of {room.name} on "
                f"{day.isoformat()} outside its opening hours.",
            )


def _ensure_free(
    store: Store, room: Room, day: date, interval: Interval, ignoring: Reservation | None
) -> None:
    if not domain.is_free(interval, store.active_intervals(room.id, day, ignoring)):
        raise AppError(
            ErrorCode.RESERVATION_CONFLICT,
            f"The room {room.name} is already booked during part of that time.",
        )


class ReservationService:
    """The application's use cases; each public method is one atomic unit of work."""

    def __init__(self, database: Database) -> None:
        """Use the given database for all reads and writes."""
        self._database = database

    def list_rooms(self) -> list[Room]:
        """All rooms sorted by id."""
        with self._database.read() as store:
            return store.list_rooms()

    def get_room(self, room_id: str) -> Room:
        """The room, or `room_not_found`."""
        with self._database.read() as store:
            return _room_or_error(store, room_id, None)

    def register_room(self, room: Room) -> Room:
        """Register a new room, or fail with `room_exists` and change nothing."""
        with self._database.write() as store:
            if store.find_room(room.id) is not None:
                raise AppError(
                    ErrorCode.ROOM_EXISTS,
                    f"A room with id '{room.id}' is already registered.",
                    "id",
                )
            store.insert_room(room)
        return room

    def find_available_rooms(self, query: AvailabilityQuery) -> list[Room]:
        """Rooms with enough capacity, open for the whole interval and free of active bookings."""
        domain.check_query_window(query.interval)
        with self._database.read() as store:
            booked = store.active_intervals_by_room(query.day)
            calendars = store.load_calendars()
            return [
                room
                for room in store.list_rooms()
                if room.capacity >= query.attendees
                and domain.fits_opening(query.interval, calendars[room.id].opening_on(query.day))
                and domain.is_free(query.interval, booked.get(room.id, []))
            ]

    def free_intervals(self, room_id: str, day: date) -> list[Interval]:
        """Maximal free intervals of a room inside its effective opening on `day`."""
        with self._database.read() as store:
            _room_or_error(store, room_id, None)
            opening = store.load_calendar(room_id).opening_on(day)
            return domain.free_intervals(opening, store.active_intervals(room_id, day))

    def get_calendar(self, room_id: str) -> RoomCalendar:
        """The weekly schedule and exceptions of a room, or `room_not_found`."""
        with self._database.read() as store:
            _room_or_error(store, room_id, None)
            return store.load_calendar(room_id)

    def replace_schedule(self, room_id: str, weekly: Mapping[Weekday, Opening]) -> RoomCalendar:
        """Store the weekly schedule, unless an active reservation would fall outside opening."""
        with self._database.write() as store:
            room = _room_or_error(store, room_id, None)
            calendar = store.load_calendar(room_id).with_weekly(weekly)
            _ensure_bookings_stay_open(store, room, calendar)
            store.save_weekly(room_id, weekly)
            return calendar

    def set_exception(self, room_id: str, day: date, opening: Opening) -> Opening:
        """Create or replace the exception of `day`, unless it would strand an active booking."""
        with self._database.write() as store:
            room = _room_or_error(store, room_id, None)
            calendar = store.load_calendar(room_id).with_exception(day, opening)
            _ensure_bookings_stay_open(store, room, calendar)
            store.save_exception(room_id, day, opening)
            return opening

    def delete_exception(self, room_id: str, day: date) -> None:
        """Remove the exception of `day`; the weekly schedule applies again."""
        with self._database.write() as store:
            room = _room_or_error(store, room_id, None)
            current = store.load_calendar(room_id)
            if day not in current.exceptions:
                raise AppError(
                    ErrorCode.EXCEPTION_NOT_FOUND,
                    f"The room {room.name} has no exception on {day.isoformat()}.",
                )
            _ensure_bookings_stay_open(store, room, current.without_exception(day))
            store.delete_exception(room_id, day)

    def list_reservations(self, day: date, room_id: str | None) -> list[Reservation]:
        """Reservations of `day`, optionally of one existing room."""
        with self._database.read() as store:
            if room_id is not None:
                _room_or_error(store, room_id, "room_id")
            return store.list_reservations(day, room_id)

    def get_reservation(self, reservation_id: str) -> Reservation:
        """The reservation, or `reservation_not_found`."""
        with self._database.read() as store:
            return _reservation_or_error(store, reservation_id)

    def book(self, request: NewReservation) -> Reservation:
        """Create an active reservation, or reject it and change nothing.

        The overlap check and the insert share one write transaction, so concurrent or repeated
        requests never produce overlapping active reservations.
        """
        with self._database.write() as store:
            room = _room_or_error(store, request.room_id, "room_id")
            opening = store.load_calendar(room.id).opening_on(request.day)
            domain.check_bookable(request.interval, opening)
            domain.check_capacity(room, request.attendees)
            _ensure_free(store, room, request.day, request.interval, None)
            return store.insert_reservation(request)

    def reschedule(self, reservation_id: str, changes: ReservationChanges) -> Reservation:
        """Move an active reservation; it must satisfy every rule of a new reservation.

        The reservation never conflicts with its own previous time. A rejected change leaves it
        exactly as it was.
        """
        with self._database.write() as store:
            current = _reservation_or_error(store, reservation_id)
            interval = Interval(
                current.interval.start if changes.start is None else changes.start,
                current.interval.end if changes.end is None else changes.end,
            )
            if interval.start >= interval.end:
                raise AppError(
                    ErrorCode.INVALID_REQUEST, "'end' must be later than 'start'.", "end"
                )
            if current.status is ReservationStatus.CANCELLED:
                raise AppError(
                    ErrorCode.RESERVATION_CANCELLED,
                    "A cancelled reservation cannot be rescheduled.",
                )
            room = _room_or_error(store, changes.room_id or current.room_id, "room_id")
            moved = replace(
                current,
                room_id=room.id,
                day=changes.day or current.day,
                interval=interval,
                attendees=changes.attendees or current.attendees,
            )
            domain.check_bookable(interval, store.load_calendar(room.id).opening_on(moved.day))
            domain.check_capacity(room, moved.attendees)
            _ensure_free(store, room, moved.day, interval, current)
            store.update_reservation(moved)
            return moved

    def cancel(self, reservation_id: str) -> Reservation:
        """Cancel a reservation; cancelling a cancelled one succeeds and changes nothing."""
        with self._database.write() as store:
            reservation = _reservation_or_error(store, reservation_id)
            if reservation.status is ReservationStatus.CANCELLED:
                return reservation
            store.mark_cancelled(reservation)
            return replace(reservation, status=ReservationStatus.CANCELLED)
