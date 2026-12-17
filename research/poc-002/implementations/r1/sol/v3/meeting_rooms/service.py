"""Reservation use cases and atomic domain decisions."""

from uuid import uuid4

from meeting_rooms.contracts import (
    Availability,
    AvailableRooms,
    CalendarException,
    FreeIntervals,
    Interval,
    NewReservation,
    Reschedule,
    Reservation,
    Room,
    RoomExceptions,
    RoomSchedule,
    WeeklySchedule,
    free_intervals,
    validate_interval,
)
from meeting_rooms.errors import AppError
from meeting_rooms.openings import effective_opening, is_open
from meeting_rooms.persistence import Session, Store


def require_room(session: Session, room_id: str, field: str | None) -> Room:
    """Resolve a room in the same transaction as the use case."""
    room = session.room(room_id)
    if room is None:
        raise AppError(404, "room_not_found", "The room was not found.", field)
    return room


def require_reservation(session: Session, reservation_id: str) -> Reservation:
    """Resolve an active or cancelled reservation."""
    reservation = session.reservation(reservation_id)
    if reservation is None:
        raise AppError(404, "reservation_not_found", "The reservation was not found.")
    return reservation


def opening(session: Session, room_id: str, date: str) -> list[Interval]:
    """Resolve stored opening inputs within the caller's consistent transaction."""
    return effective_opening(session.schedule(room_id), date, session.exception(room_id, date))


def check_booking(session: Session, request: NewReservation, exclude_id: str | None = None) -> None:
    """Apply the same room, opening, capacity and occupancy rules to creates and moves."""
    room = require_room(session, request.room_id, "room_id")
    if not is_open(opening(session, room.id, request.date), request.start, request.end):
        raise AppError(
            422, "outside_opening_hours", "The room is closed for part of this interval.", "end"
        )
    if request.attendees > room.capacity:
        raise AppError(422, "capacity_exceeded", "Attendees exceed room capacity.", "attendees")
    if session.occupied(room.id, request.date, request.start, request.end, exclude_id):
        raise AppError(409, "reservation_conflict", "This room is already booked for that time.")


def check_opening(reservations: list[Reservation], openings: list[Interval]) -> None:
    """Reject the whole change if any active reservation would be outside opening."""
    if any(
        item.status == "active" and not is_open(openings, item.start, item.end)
        for item in reservations
    ):
        raise AppError(
            409, "opening_conflict", "The opening change would exclude an active reservation."
        )


class ReservationsService:
    """Coordinate domain rules with the concrete local SQLite store."""

    def __init__(self, store: Store) -> None:
        """Use the local transaction owner directly."""
        self.store = store

    def register_room(self, room: Room) -> Room:
        """Reject duplicate ids without changing any state."""
        with self.store.transaction(write=True) as session:
            if session.room(room.id) is not None:
                raise AppError(409, "room_exists", "This room ID is already registered.", "id")
            session.add_room(room)
        return room

    def availability(self, request: Availability) -> AvailableRooms:
        """Return every sufficiently large, unoccupied room in id order."""
        validate_interval(request)
        with self.store.transaction() as session:
            rooms = [
                room
                for room in session.rooms()
                if room.capacity >= request.attendees
                and is_open(opening(session, room.id, request.date), request.start, request.end)
                and not session.occupied(room.id, request.date, request.start, request.end)
            ]
        return AvailableRooms(**request.model_dump(), rooms=rooms)

    def book(self, request: NewReservation) -> Reservation:
        """Check capacity and occupancy under the same writer lock as insertion."""
        validate_interval(request)
        with self.store.transaction(write=True) as session:
            check_booking(session, request)
            reservation = Reservation(**request.model_dump(), id=str(uuid4()), status="active")
            session.add_reservation(reservation)
        return reservation

    def reschedule(self, reservation_id: str, changes: Reschedule) -> Reservation:
        """Validate a merged result and update atomically, excluding its own old occupancy."""
        with self.store.transaction(write=True) as session:
            previous = require_reservation(session, reservation_id)
            updated = Reservation.model_validate(
                {**previous.model_dump(), **changes.model_dump(exclude_unset=True)}
            )
            validate_interval(updated)
            if previous.status == "cancelled":
                raise AppError(
                    409, "reservation_cancelled", "A cancelled reservation cannot be rescheduled."
                )
            check_booking(session, updated, previous.id)
            session.update_reservation(updated)
            return updated

    def cancel(self, reservation_id: str) -> Reservation:
        """Preserve identity and return the same result on repeated cancellation."""
        with self.store.transaction(write=True) as session:
            reservation = require_reservation(session, reservation_id)
            session.cancel(reservation.id)
            return reservation.model_copy(update={"status": "cancelled"})

    def free(self, room_id: str, date: str) -> FreeIntervals:
        """Compute maximal gaps without imposing the individual booking duration limit."""
        with self.store.transaction() as session:
            require_room(session, room_id, None)
            reservations = session.reservations(date, room_id)
            openings = opening(session, room_id, date)
        return FreeIntervals(
            room_id=room_id, date=date, intervals=free_intervals(reservations, openings)
        )

    def schedule(self, room_id: str) -> RoomSchedule:
        """Return all weekdays, supplying the default without storing it."""
        with self.store.transaction() as session:
            require_room(session, room_id, None)
            return RoomSchedule(room_id=room_id, weekly=session.schedule(room_id))

    def save_schedule(self, room_id: str, weekly: WeeklySchedule) -> RoomSchedule:
        """Check every active date using its exception before replacing the weekly schedule."""
        with self.store.transaction(write=True) as session:
            require_room(session, room_id, None)
            for reservation in session.active_reservations(room_id):
                openings = effective_opening(
                    weekly, reservation.date, session.exception(room_id, reservation.date)
                )
                check_opening([reservation], openings)
            session.save_schedule(room_id, weekly)
        return RoomSchedule(room_id=room_id, weekly=weekly)

    def exceptions(self, room_id: str) -> RoomExceptions:
        """Return date-sorted exceptions, preserving explicit closures."""
        with self.store.transaction() as session:
            require_room(session, room_id, None)
            return RoomExceptions(room_id=room_id, exceptions=session.exceptions(room_id))

    def save_exception(self, room_id: str, exception: CalendarException) -> CalendarException:
        """Reject a date replacement that would strand an active reservation."""
        with self.store.transaction(write=True) as session:
            require_room(session, room_id, None)
            openings = effective_opening(session.schedule(room_id), exception.date, exception)
            check_opening(session.reservations(exception.date, room_id), openings)
            session.save_exception(room_id, exception)
        return exception

    def delete_exception(self, room_id: str, date: str) -> None:
        """Restore weekly opening only when all active reservations still fit."""
        with self.store.transaction(write=True) as session:
            require_room(session, room_id, None)
            if session.exception(room_id, date) is None:
                raise AppError(404, "exception_not_found", "The calendar exception was not found.")
            openings = effective_opening(session.schedule(room_id), date, None)
            check_opening(session.reservations(date, room_id), openings)
            session.delete_exception(room_id, date)
