"""SQLite persistence: schema, connections, transactions and row mapping.

Only this module knows tables and SQL. Business rules (including the definition of overlap) stay
in `domain`; the store hands the rules the data they need, and callers decide inside the same
transaction, so a check and the write that depends on it cannot interleave with another writer.

Reservation ids are `r-NNN` derived from the table's auto-increment sequence, which SQLite never
reuses, so ids are unique and never reused. The default rollback journal is kept on purpose: a
read-only request never writes to the database directory.

A room's calendar is stored as two small aggregates that are always read and replaced whole: one
`room_schedules` row (the weekly schedule as JSON; no row means the default schedule) and one
`calendar_exceptions` row per date. Openings are JSON lists of `[start_minute, end_minute]`; an
empty list is a closed date, which a relational child table could not represent without a marker row.
"""

import json
import re
import sqlite3
from collections.abc import Iterator, Mapping
from contextlib import AbstractContextManager, closing, contextmanager
from datetime import date
from pathlib import Path

from meeting_rooms.domain import (
    Interval,
    NewReservation,
    Opening,
    Reservation,
    ReservationStatus,
    Room,
    RoomCalendar,
    Weekday,
)

BUSY_TIMEOUT_SECONDS = 30.0
_MAX_SEQUENCE = 2**62
_RESERVATION_ID = re.compile(r"r-([0-9]+)")

_SCHEMA = """
CREATE TABLE rooms (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity BETWEEN 1 AND 200)
);
CREATE TABLE reservations (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id TEXT NOT NULL REFERENCES rooms (id),
    day TEXT NOT NULL,
    start_minute INTEGER NOT NULL,
    end_minute INTEGER NOT NULL,
    title TEXT NOT NULL,
    attendees INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('active', 'cancelled')),
    CHECK (start_minute < end_minute)
);
CREATE TABLE room_schedules (
    room_id TEXT PRIMARY KEY REFERENCES rooms (id),
    weekly TEXT NOT NULL
);
CREATE TABLE calendar_exceptions (
    room_id TEXT NOT NULL REFERENCES rooms (id),
    day TEXT NOT NULL,
    intervals TEXT NOT NULL,
    PRIMARY KEY (room_id, day)
);
CREATE INDEX reservations_by_day ON reservations (day, room_id);
"""

_RESERVATION_COLUMNS = "seq, room_id, day, start_minute, end_minute, title, attendees, status"


def format_reservation_id(sequence: int) -> str:
    """Public id of the reservation stored under `sequence`."""
    return f"r-{sequence:03d}"


def parse_reservation_sequence(reservation_id: str) -> int | None:
    """Sequence number behind an id, or None when the text is not a canonical reservation id."""
    match = _RESERVATION_ID.fullmatch(reservation_id)
    if match is None:
        return None
    sequence = int(match.group(1)) if len(match.group(1)) <= 18 else _MAX_SEQUENCE
    if sequence >= _MAX_SEQUENCE or format_reservation_id(sequence) != reservation_id:
        return None
    return sequence


def _sequence(reservation: Reservation) -> int:
    sequence = parse_reservation_sequence(reservation.id)
    if sequence is None:
        raise ValueError(f"'{reservation.id}' is not a stored reservation id")
    return sequence


def _room_from_row(row: sqlite3.Row) -> Room:
    return Room(id=row["id"], name=row["name"], capacity=row["capacity"])


def _reservation_from_row(row: sqlite3.Row) -> Reservation:
    return Reservation(
        id=format_reservation_id(row["seq"]),
        room_id=row["room_id"],
        day=date.fromisoformat(row["day"]),
        interval=Interval(row["start_minute"], row["end_minute"]),
        title=row["title"],
        attendees=row["attendees"],
        status=ReservationStatus(row["status"]),
    )


def _encode_opening(opening: Opening) -> list[list[int]]:
    return [[interval.start, interval.end] for interval in opening]


def _decode_opening(items: list[list[int]]) -> Opening:
    return tuple(Interval(start, end) for start, end in items)


def _calendar(weekly_json: str | None, exceptions: list[sqlite3.Row]) -> RoomCalendar:
    default = RoomCalendar.default()
    weekly = default.weekly
    if weekly_json is not None:
        stored = json.loads(weekly_json)
        weekly = {weekday: _decode_opening(stored[weekday.value]) for weekday in Weekday}
    return RoomCalendar(
        weekly=weekly,
        exceptions={
            date.fromisoformat(row["day"]): _decode_opening(json.loads(row["intervals"]))
            for row in exceptions
        },
    )


class Store:
    """Queries and commands on one open connection (inside a read or a write transaction)."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        """Wrap a connection that is inside an open transaction."""
        self._connection = connection

    # rooms

    def list_rooms(self) -> list[Room]:
        """All rooms sorted by id."""
        rows = self._connection.execute("SELECT id, name, capacity FROM rooms ORDER BY id")
        return [_room_from_row(row) for row in rows]

    def find_room(self, room_id: str) -> Room | None:
        """The room with exactly this id, or None."""
        row = self._connection.execute(
            "SELECT id, name, capacity FROM rooms WHERE id = ?", (room_id,)
        ).fetchone()
        return None if row is None else _room_from_row(row)

    def insert_room(self, room: Room) -> None:
        """Store a room; the caller has checked that the id is free."""
        self._connection.execute(
            "INSERT INTO rooms (id, name, capacity) VALUES (?, ?, ?)",
            (room.id, room.name, room.capacity),
        )

    # calendars

    def load_calendar(self, room_id: str) -> RoomCalendar:
        """The weekly schedule and exceptions of a room (the default calendar if unconfigured)."""
        return self.load_calendars().get(room_id, RoomCalendar.default())

    def load_calendars(self) -> dict[str, RoomCalendar]:
        """The calendar of every room; rooms without configuration get the default one."""
        weekly = {
            row["room_id"]: row["weekly"]
            for row in self._connection.execute("SELECT room_id, weekly FROM room_schedules")
        }
        exceptions: dict[str, list[sqlite3.Row]] = {}
        for row in self._connection.execute(
            "SELECT room_id, day, intervals FROM calendar_exceptions ORDER BY day"
        ):
            exceptions.setdefault(row["room_id"], []).append(row)
        return {
            room.id: _calendar(weekly.get(room.id), exceptions.get(room.id, []))
            for room in self.list_rooms()
        }

    def save_weekly(self, room_id: str, weekly: Mapping[Weekday, Opening]) -> None:
        """Create or replace the weekly schedule of a room."""
        encoded = {weekday.value: _encode_opening(weekly[weekday]) for weekday in Weekday}
        self._connection.execute(
            "INSERT OR REPLACE INTO room_schedules (room_id, weekly) VALUES (?, ?)",
            (room_id, json.dumps(encoded)),
        )

    def save_exception(self, room_id: str, day: date, opening: Opening) -> None:
        """Create or replace the exception of a room on `day`."""
        self._connection.execute(
            "INSERT OR REPLACE INTO calendar_exceptions (room_id, day, intervals) VALUES (?, ?, ?)",
            (room_id, day.isoformat(), json.dumps(_encode_opening(opening))),
        )

    def delete_exception(self, room_id: str, day: date) -> None:
        """Remove the exception of a room on `day` (no-op when there is none)."""
        self._connection.execute(
            "DELETE FROM calendar_exceptions WHERE room_id = ? AND day = ?",
            (room_id, day.isoformat()),
        )

    # reservations

    def find_reservation(self, reservation_id: str) -> Reservation | None:
        """The reservation with this canonical id (any status), or None."""
        sequence = parse_reservation_sequence(reservation_id)
        if sequence is None:
            return None
        row = self._connection.execute(
            f"SELECT {_RESERVATION_COLUMNS} FROM reservations WHERE seq = ?",  # noqa: S608
            (sequence,),
        ).fetchone()
        return None if row is None else _reservation_from_row(row)

    def list_reservations(self, day: date, room_id: str | None) -> list[Reservation]:
        """Reservations of both statuses on `day`, sorted by room id, start and id."""
        rows = self._connection.execute(
            f"SELECT {_RESERVATION_COLUMNS} FROM reservations "  # noqa: S608
            "WHERE day = ? AND (? IS NULL OR room_id = ?)",
            (day.isoformat(), room_id, room_id),
        )
        reservations = [_reservation_from_row(row) for row in rows]
        return sorted(reservations, key=lambda r: (r.room_id, r.interval.start, r.id))

    def active_intervals_by_room(self, day: date) -> dict[str, list[Interval]]:
        """Intervals of the `active` reservations on `day`, grouped by room id."""
        rows = self._connection.execute(
            "SELECT room_id, start_minute, end_minute FROM reservations "
            "WHERE day = ? AND status = 'active'",
            (day.isoformat(),),
        )
        grouped: dict[str, list[Interval]] = {}
        for row in rows:
            grouped.setdefault(row["room_id"], []).append(Interval(row[1], row[2]))
        return grouped

    def active_intervals(
        self, room_id: str, day: date, excluding: Reservation | None = None
    ) -> list[Interval]:
        """Intervals of a room's `active` reservations on `day`, without the `excluding` one."""
        rows = self._connection.execute(
            "SELECT start_minute, end_minute FROM reservations "
            "WHERE room_id = ? AND day = ? AND status = 'active' AND seq IS NOT ?",
            (room_id, day.isoformat(), None if excluding is None else _sequence(excluding)),
        )
        return [Interval(row[0], row[1]) for row in rows]

    def active_bookings_of_room(self, room_id: str) -> list[tuple[date, Interval]]:
        """Date and interval of every `active` reservation of a room, on any date."""
        rows = self._connection.execute(
            "SELECT day, start_minute, end_minute FROM reservations "
            "WHERE room_id = ? AND status = 'active'",
            (room_id,),
        )
        return [(date.fromisoformat(row[0]), Interval(row[1], row[2])) for row in rows]

    def update_reservation(self, reservation: Reservation) -> None:
        """Store the room, date, interval and attendees of an existing reservation."""
        self._connection.execute(
            "UPDATE reservations SET room_id = ?, day = ?, start_minute = ?, end_minute = ?, "
            "attendees = ? WHERE seq = ?",
            (
                reservation.room_id,
                reservation.day.isoformat(),
                reservation.interval.start,
                reservation.interval.end,
                reservation.attendees,
                _sequence(reservation),
            ),
        )

    def insert_reservation(self, new: NewReservation) -> Reservation:
        """Store a new active reservation and assign its id; the caller has checked the rules."""
        cursor = self._connection.execute(
            "INSERT INTO reservations "
            "(room_id, day, start_minute, end_minute, title, attendees, status) "
            "VALUES (?, ?, ?, ?, ?, ?, 'active')",
            (
                new.room_id,
                new.day.isoformat(),
                new.interval.start,
                new.interval.end,
                new.title,
                new.attendees,
            ),
        )
        return Reservation(
            id=format_reservation_id(cursor.lastrowid or 0),
            room_id=new.room_id,
            day=new.day,
            interval=new.interval,
            title=new.title,
            attendees=new.attendees,
            status=ReservationStatus.ACTIVE,
        )

    def insert_seed_reservation(self, reservation: Reservation) -> None:
        """Insert a reservation with a given id (seed data only)."""
        sequence = parse_reservation_sequence(reservation.id)
        if sequence is None:
            raise ValueError(f"seed reservation id '{reservation.id}' must look like r-001")
        self._connection.execute(
            f"INSERT INTO reservations ({_RESERVATION_COLUMNS}) "  # noqa: S608
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                sequence,
                reservation.room_id,
                reservation.day.isoformat(),
                reservation.interval.start,
                reservation.interval.end,
                reservation.title,
                reservation.attendees,
                reservation.status.value,
            ),
        )

    def mark_cancelled(self, reservation: Reservation) -> None:
        """Set the status of an existing reservation to cancelled."""
        self._connection.execute(
            "UPDATE reservations SET status = 'cancelled' WHERE seq = ?", (_sequence(reservation),)
        )


class Database:
    """A SQLite database file; every operation opens its own short-lived connection."""

    def __init__(self, path: Path) -> None:
        """Refer to the database file at `path` (it must already exist)."""
        self._path = path

    @classmethod
    def create(cls, path: Path) -> "Database":
        """Create a new database file with the current schema and no rows."""
        with closing(sqlite3.connect(path)) as connection:
            connection.executescript(_SCHEMA)
        return cls(path)

    def _connect(self) -> sqlite3.Connection:
        # isolation_level=None: transactions are explicit (BEGIN ... COMMIT) in `read`/`write`.
        connection = sqlite3.connect(self._path, timeout=BUSY_TIMEOUT_SECONDS, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @contextmanager
    def _transaction(self, begin: str) -> Iterator[Store]:
        with closing(self._connect()) as connection:
            connection.execute(begin)
            try:
                yield Store(connection)
            except BaseException:
                connection.execute("ROLLBACK")
                raise
            connection.execute("COMMIT")

    def read(self) -> AbstractContextManager[Store]:
        """Open a consistent snapshot for read-only work; nothing is ever written."""
        return self._transaction("BEGIN")

    def write(self) -> AbstractContextManager[Store]:
        """Open an exclusive write transaction; commit on success, roll back on any error."""
        return self._transaction("BEGIN IMMEDIATE")
