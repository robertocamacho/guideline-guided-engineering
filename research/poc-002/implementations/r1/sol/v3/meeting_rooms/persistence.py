"""SQLite transactions and row mapping; no HTTP or booking policy."""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from meeting_rooms.contracts import CalendarException, Reservation, Room, WeeklySchedule
from meeting_rooms.errors import AppError
from meeting_rooms.openings import default_schedule

SCHEMA = (
    "CREATE TABLE rooms (id TEXT PRIMARY KEY, name TEXT NOT NULL, capacity INTEGER NOT NULL)",
    """CREATE TABLE reservations (
        id TEXT PRIMARY KEY, room_id TEXT NOT NULL REFERENCES rooms(id),
        date TEXT NOT NULL, start TEXT NOT NULL, end TEXT NOT NULL,
        title TEXT NOT NULL, attendees INTEGER NOT NULL,
        status TEXT NOT NULL CHECK(status IN ('active','cancelled'))
    )""",
    "CREATE INDEX occupancy ON reservations(room_id, date, status, start, end)",
    """CREATE TABLE schedules (
        room_id TEXT PRIMARY KEY REFERENCES rooms(id), weekly TEXT NOT NULL
    )""",
    """CREATE TABLE exceptions (
        room_id TEXT NOT NULL REFERENCES rooms(id), date TEXT NOT NULL, opening TEXT NOT NULL,
        PRIMARY KEY(room_id, date)
    )""",
)


class Session:
    """Operations bound to one connection and transaction."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        """Bind row operations to the caller's transaction."""
        self.connection = connection

    def rooms(self) -> list[Room]:
        """Read rooms in deterministic id order."""
        return [
            Room.model_validate(dict(row))
            for row in self.connection.execute("SELECT id, name, capacity FROM rooms ORDER BY id")
        ]

    def room(self, room_id: str) -> Room | None:
        """Look up a room without creating any state."""
        row = self.connection.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
        return Room.model_validate(dict(row)) if row else None

    def add_room(self, room: Room) -> None:
        """Insert the supplied immutable room."""
        self.connection.execute(
            "INSERT INTO rooms VALUES (?, ?, ?)", (room.id, room.name, room.capacity)
        )

    def reservations(self, date: str, room_id: str | None = None) -> list[Reservation]:
        """Read both statuses with the API's deterministic ordering."""
        rows = self.connection.execute(
            """SELECT * FROM reservations WHERE date = ? AND (? IS NULL OR room_id = ?)
               ORDER BY room_id, start, id""",
            (date, room_id, room_id),
        )
        return [Reservation.model_validate(dict(row)) for row in rows]

    def reservation(self, reservation_id: str) -> Reservation | None:
        """Read a reservation by its permanent identity."""
        row = self.connection.execute(
            "SELECT * FROM reservations WHERE id = ?", (reservation_id,)
        ).fetchone()
        return Reservation.model_validate(dict(row)) if row else None

    def occupied(
        self, room_id: str, date: str, start: str, end: str, exclude_id: str | None = None
    ) -> bool:
        """Use the single half-open overlap predicate for all occupancy checks."""
        return (
            self.connection.execute(
                """SELECT 1 FROM reservations WHERE room_id = ? AND date = ? AND status = 'active'
               AND start < ? AND end > ? AND (? IS NULL OR id != ?) LIMIT 1""",
                (room_id, date, end, start, exclude_id, exclude_id),
            ).fetchone()
            is not None
        )

    def add_reservation(self, reservation: Reservation) -> None:
        """Store all fields explicitly; identity and cancelled history are retained."""
        self.connection.execute(
            "INSERT INTO reservations VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                reservation.id,
                reservation.room_id,
                reservation.date,
                reservation.start,
                reservation.end,
                reservation.title,
                reservation.attendees,
                reservation.status,
            ),
        )

    def cancel(self, reservation_id: str) -> None:
        """Repeated cancellation performs no additional write."""
        self.connection.execute(
            "UPDATE reservations SET status = 'cancelled' WHERE id = ? AND status = 'active'",
            (reservation_id,),
        )

    def update_reservation(self, reservation: Reservation) -> None:
        """Replace editable fields while preserving identity, title and status."""
        self.connection.execute(
            """UPDATE reservations SET room_id = ?, date = ?, start = ?, end = ?, attendees = ?
               WHERE id = ?""",
            (
                reservation.room_id,
                reservation.date,
                reservation.start,
                reservation.end,
                reservation.attendees,
                reservation.id,
            ),
        )

    def active_reservations(self, room_id: str) -> list[Reservation]:
        """All active dates affected by a weekly replacement."""
        rows = self.connection.execute(
            "SELECT * FROM reservations WHERE room_id = ? AND status = 'active' ORDER BY date, start",
            (room_id,),
        )
        return [Reservation.model_validate(dict(row)) for row in rows]

    def schedule(self, room_id: str) -> WeeklySchedule:
        """Return a stored document or a computed default, without writing."""
        row = self.connection.execute(
            "SELECT weekly FROM schedules WHERE room_id = ?", (room_id,)
        ).fetchone()
        return WeeklySchedule.model_validate_json(row["weekly"]) if row else default_schedule()

    def save_schedule(self, room_id: str, weekly: WeeklySchedule) -> None:
        """Replace one whole validated weekly document."""
        self.connection.execute(
            """INSERT INTO schedules VALUES (?, ?) ON CONFLICT(room_id)
               DO UPDATE SET weekly = excluded.weekly""",
            (room_id, weekly.model_dump_json()),
        )

    def exceptions(self, room_id: str) -> list[CalendarException]:
        """Read all exceptions in ISO date order."""
        rows = self.connection.execute(
            "SELECT opening FROM exceptions WHERE room_id = ? ORDER BY date", (room_id,)
        )
        return [CalendarException.model_validate_json(row["opening"]) for row in rows]

    def exception(self, room_id: str, date: str) -> CalendarException | None:
        """Distinguish a missing override from an explicit closed date."""
        row = self.connection.execute(
            "SELECT opening FROM exceptions WHERE room_id = ? AND date = ?", (room_id, date)
        ).fetchone()
        return CalendarException.model_validate_json(row["opening"]) if row else None

    def save_exception(self, room_id: str, exception: CalendarException) -> None:
        """Create or replace one date override."""
        self.connection.execute(
            """INSERT INTO exceptions VALUES (?, ?, ?) ON CONFLICT(room_id, date)
               DO UPDATE SET opening = excluded.opening""",
            (room_id, exception.date, exception.model_dump_json()),
        )

    def delete_exception(self, room_id: str, date: str) -> None:
        """Remove an existing override after the caller checks opening conflicts."""
        self.connection.execute(
            "DELETE FROM exceptions WHERE room_id = ? AND date = ?", (room_id, date)
        )


class Store:
    """Connection owner; serializes writers before they check availability."""

    def __init__(self, directory: Path, seed: Path) -> None:
        """Atomically initialize the schema and seed only when absent."""
        directory.mkdir(parents=True, exist_ok=True)
        self.path = directory / "reservations.sqlite3"
        with self.transaction(write=True) as session:
            exists = session.connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'rooms'"
            ).fetchone()
            if exists:
                if not session.connection.execute(
                    "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'schedules'"
                ).fetchone():
                    raise RuntimeError(
                        "Previous seed database: reset DATA_DIR to use the new seed."
                    )
                return
            for statement in SCHEMA:
                session.connection.execute(statement)
            source = json.loads(seed.read_text(encoding="utf-8"))
            for room in source["rooms"]:
                session.add_room(Room.model_validate(room))
            for reservation in source["reservations"]:
                session.add_reservation(Reservation.model_validate(reservation))
            for room_id, weekly in source.get("schedules", {}).items():
                session.save_schedule(room_id, WeeklySchedule.model_validate(weekly))
            for room_id, exceptions in source.get("exceptions", {}).items():
                for exception in exceptions:
                    session.save_exception(room_id, CalendarException.model_validate(exception))

    @contextmanager
    def transaction(self, *, write: bool = False) -> Iterator[Session]:
        """Commit or roll back; classify lock contention as transient, propagate bugs."""
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            with connection:
                yield Session(connection)
        except sqlite3.OperationalError as exc:
            if exc.sqlite_errorcode not in {sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED}:
                raise
            raise AppError(
                503, "storage_unavailable", "Storage is temporarily unavailable."
            ) from exc
        finally:
            connection.close()
