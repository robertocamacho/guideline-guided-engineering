"""SQLite persistence. Every mutation holds a write lock through its validation."""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Any

from backend.schedules import (
    WEEKDAYS,
    Intervals,
    Weekly,
    contains,
    default_weekly,
    merged,
)
from backend.validation import ApiError, BookingInput, PatchInput, RoomInput, SearchInput, validate

ROOT = Path(__file__).resolve().parent.parent


class Store:
    def __init__(self, directory: Path):
        directory.mkdir(parents=True, exist_ok=True)
        self.path = directory / "reservations.sqlite3"
        self.initialize()

    @contextmanager
    def connection(self, *, write: bool = False) -> Iterator[sqlite3.Connection]:
        db = sqlite3.connect(self.path, timeout=30)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        try:
            if write:
                db.execute("BEGIN IMMEDIATE")
            yield db
            if write:
                db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def initialize(self) -> None:
        with self.connection(write=True) as db:
            if db.execute("SELECT name FROM sqlite_master WHERE name = 'rooms'").fetchone():
                return
            db.execute(
                "CREATE TABLE rooms (id TEXT PRIMARY KEY, name TEXT NOT NULL, "
                "capacity INTEGER NOT NULL CHECK(capacity BETWEEN 1 AND 200))"
            )
            db.execute(
                "CREATE TABLE reservations (sequence INTEGER PRIMARY KEY AUTOINCREMENT, "
                "id TEXT UNIQUE, room_id TEXT NOT NULL REFERENCES rooms(id), date TEXT NOT NULL, "
                "start TEXT NOT NULL, end TEXT NOT NULL, title TEXT NOT NULL, "
                "attendees INTEGER NOT NULL CHECK(attendees >= 1), "
                "status TEXT NOT NULL CHECK(status IN ('active', 'cancelled')))"
            )
            db.execute("CREATE INDEX daily_bookings ON reservations(room_id, date, status, start)")
            db.execute(
                "CREATE TABLE schedules (room_id TEXT PRIMARY KEY REFERENCES rooms(id), weekly TEXT NOT NULL)"
            )
            db.execute(
                "CREATE TABLE exceptions (room_id TEXT NOT NULL REFERENCES rooms(id), "
                "date TEXT NOT NULL, intervals TEXT NOT NULL, PRIMARY KEY(room_id, date))"
            )
            seed = json.loads((ROOT / "fixtures" / "seed.json").read_text())
            db.executemany(
                "INSERT INTO rooms(id, name, capacity) VALUES (:id, :name, :capacity)",
                seed["rooms"],
            )
            db.executemany(
                "INSERT INTO reservations(id, room_id, date, start, end, title, attendees, status) "
                "VALUES (:id, :room_id, :date, :start, :end, :title, :attendees, :status)",
                seed["reservations"],
            )

            db.executemany(
                "INSERT INTO schedules VALUES (?, ?)",
                [
                    (room_id, json.dumps(weekly))
                    for room_id, weekly in seed.get("schedules", {}).items()
                ],
            )
            db.executemany(
                "INSERT INTO exceptions VALUES (?, ?, ?)",
                [
                    (room_id, item["date"], json.dumps(item["intervals"]))
                    for room_id, items in seed.get("exceptions", {}).items()
                    for item in items
                ],
            )

    def rooms(self) -> list[dict[str, Any]]:
        with self.connection() as db:
            return [
                dict(row) for row in db.execute("SELECT id, name, capacity FROM rooms ORDER BY id")
            ]

    @staticmethod
    def room(db: sqlite3.Connection, room_id: str, field: str | None = None) -> dict[str, Any]:
        row = db.execute("SELECT id, name, capacity FROM rooms WHERE id = ?", (room_id,)).fetchone()
        if row is None:
            raise ApiError(404, "room_not_found", "The room was not found.", field)
        return dict(row)

    def get_room(self, room_id: str) -> dict[str, Any]:
        with self.connection() as db:
            return self.room(db, room_id)

    def add_room(self, value: RoomInput) -> dict[str, Any]:
        with self.connection(write=True) as db:
            if db.execute("SELECT 1 FROM rooms WHERE id = ?", (value.id,)).fetchone():
                raise ApiError(409, "room_exists", "That room ID is already registered.", "id")
            result = value.model_dump()
            db.execute("INSERT INTO rooms VALUES (:id, :name, :capacity)", result)
            return result

    def available(self, value: SearchInput) -> list[dict[str, Any]]:
        if value.attendees > 200:
            return []
        with self.connection() as db:
            rows = db.execute(
                "SELECT id, name, capacity FROM rooms WHERE capacity >= :attendees "
                "AND NOT EXISTS (SELECT 1 FROM reservations b WHERE b.room_id = rooms.id "
                "AND b.date = :date AND b.status = 'active' AND b.start < :end AND b.end > :start) "
                "ORDER BY id",
                value.model_dump(),
            )
            return [
                dict(row)
                for row in rows
                if contains(self.effective(db, row["id"], value.date), value.start, value.end)
            ]

    def free_intervals(self, room_id: str, day: str) -> list[dict[str, str]]:
        with self.connection() as db:
            self.room(db, room_id)
            rows = db.execute(
                "SELECT start, end FROM reservations WHERE room_id = ? AND date = ? "
                "AND status = 'active' ORDER BY start",
                (room_id, day),
            ).fetchall()
            intervals: Intervals = []
            for opening in merged(self.effective(db, room_id, day)):
                cursor = opening["start"]
                for row in rows:
                    if row["end"] <= cursor or row["start"] >= opening["end"]:
                        continue
                    if cursor < row["start"]:
                        intervals.append({"start": cursor, "end": row["start"]})
                    cursor = max(cursor, row["end"])
                if cursor < opening["end"]:
                    intervals.append({"start": cursor, "end": opening["end"]})
            return intervals

    def reservations(self, day: str, room_id: str | None) -> list[dict[str, Any]]:
        with self.connection() as db:
            if room_id is not None:
                self.room(db, room_id, "room_id")
            rows = db.execute(
                "SELECT id, room_id, date, start, end, title, attendees, status FROM reservations "
                "WHERE date = ? AND (? IS NULL OR room_id = ?) ORDER BY room_id, start, id",
                (day, room_id, room_id),
            )
            return [dict(row) for row in rows]

    @staticmethod
    def reservation(db: sqlite3.Connection, booking_id: str) -> dict[str, Any]:
        row = db.execute(
            "SELECT id, room_id, date, start, end, title, attendees, status "
            "FROM reservations WHERE id = ?",
            (booking_id,),
        ).fetchone()
        if row is None:
            raise ApiError(404, "reservation_not_found", "The reservation was not found.")
        return dict(row)

    def get_reservation(self, booking_id: str) -> dict[str, Any]:
        with self.connection() as db:
            return self.reservation(db, booking_id)

    def book(self, value: BookingInput) -> dict[str, Any]:
        with self.connection(write=True) as db:
            self.check_booking(db, value)
            params = value.model_dump()
            cursor = db.execute(
                "INSERT INTO reservations(room_id, date, start, end, title, attendees, status) "
                "VALUES (:room_id, :date, :start, :end, :title, :attendees, 'active')",
                params,
            )
            booking_id = f"booking-{cursor.lastrowid}"
            db.execute(
                "UPDATE reservations SET id = ? WHERE sequence = ?", (booking_id, cursor.lastrowid)
            )
            return self.reservation(db, booking_id)

    def cancel(self, booking_id: str) -> dict[str, Any]:
        with self.connection(write=True) as db:
            result = self.reservation(db, booking_id)
            if result["status"] == "active":
                db.execute(
                    "UPDATE reservations SET status = 'cancelled' WHERE id = ?", (booking_id,)
                )
                result["status"] = "cancelled"
            return result

    @staticmethod
    def weekly(db: sqlite3.Connection, room_id: str) -> Weekly:
        row = db.execute("SELECT weekly FROM schedules WHERE room_id = ?", (room_id,)).fetchone()
        return json.loads(row["weekly"]) if row else default_weekly()

    @classmethod
    def effective(cls, db: sqlite3.Connection, room_id: str, day: str) -> Intervals:
        row = db.execute(
            "SELECT intervals FROM exceptions WHERE room_id = ? AND date = ?", (room_id, day)
        ).fetchone()
        if row is not None:
            return json.loads(row["intervals"])
        return cls.weekly(db, room_id)[WEEKDAYS[date.fromisoformat(day).weekday()]]

    def get_schedule(self, room_id: str) -> dict[str, Any]:
        with self.connection() as db:
            self.room(db, room_id)
            return {"room_id": room_id, "weekly": self.weekly(db, room_id)}

    @classmethod
    def check_openings(cls, db: sqlite3.Connection, room_id: str) -> None:
        for row in db.execute(
            "SELECT date, start, end FROM reservations WHERE room_id = ? AND status = 'active'",
            (room_id,),
        ):
            if not contains(cls.effective(db, room_id, row["date"]), row["start"], row["end"]):
                raise ApiError(
                    409,
                    "opening_conflict",
                    "The opening change would exclude an active reservation.",
                )

    def set_schedule(self, room_id: str, weekly: Weekly) -> dict[str, Any]:
        with self.connection(write=True) as db:
            self.room(db, room_id)
            db.execute(
                "INSERT INTO schedules VALUES (?, ?) ON CONFLICT(room_id) DO UPDATE SET weekly = excluded.weekly",
                (room_id, json.dumps(weekly)),
            )
            self.check_openings(db, room_id)
            return {"room_id": room_id, "weekly": weekly}

    def get_exceptions(self, room_id: str) -> dict[str, Any]:
        with self.connection() as db:
            self.room(db, room_id)
            return {
                "room_id": room_id,
                "exceptions": [
                    {"date": row["date"], "intervals": json.loads(row["intervals"])}
                    for row in db.execute(
                        "SELECT date, intervals FROM exceptions WHERE room_id = ? ORDER BY date",
                        (room_id,),
                    )
                ],
            }

    def set_exception(self, room_id: str, day: str, intervals: Intervals) -> dict[str, Any]:
        with self.connection(write=True) as db:
            self.room(db, room_id)
            db.execute(
                "INSERT INTO exceptions VALUES (?, ?, ?) ON CONFLICT(room_id, date) "
                "DO UPDATE SET intervals = excluded.intervals",
                (room_id, day, json.dumps(intervals)),
            )
            self.check_openings(db, room_id)
            return {"date": day, "intervals": intervals}

    def delete_exception(self, room_id: str, day: str) -> None:
        with self.connection(write=True) as db:
            self.room(db, room_id)
            cursor = db.execute(
                "DELETE FROM exceptions WHERE room_id = ? AND date = ?", (room_id, day)
            )
            if not cursor.rowcount:
                raise ApiError(404, "exception_not_found", "The calendar exception was not found.")
            self.check_openings(db, room_id)

    @classmethod
    def check_booking(
        cls, db: sqlite3.Connection, value: BookingInput, exclude_id: str = ""
    ) -> None:
        value.check_hours()
        room = cls.room(db, value.room_id, "room_id")
        if not contains(cls.effective(db, value.room_id, value.date), value.start, value.end):
            raise ApiError(
                422, "outside_opening_hours", "The room is not open for this whole interval.", "end"
            )
        if value.attendees > room["capacity"]:
            raise ApiError(
                422, "capacity_exceeded", "Attendees exceed this room's capacity.", "attendees"
            )
        if db.execute(
            "SELECT 1 FROM reservations WHERE room_id = :room_id AND date = :date "
            "AND status = 'active' AND start < :end AND end > :start AND id != :exclude_id",
            {**value.model_dump(), "exclude_id": exclude_id},
        ).fetchone():
            raise ApiError(409, "reservation_conflict", "This room is already booked at that time.")

    def reschedule(self, booking_id: str, patch: PatchInput) -> dict[str, Any]:
        with self.connection(write=True) as db:
            previous = self.reservation(db, booking_id)
            value = validate(
                BookingInput,
                {
                    **{key: val for key, val in previous.items() if key not in {"id", "status"}},
                    **patch.model_dump(exclude_unset=True),
                },
            )
            if previous["status"] == "cancelled":
                raise ApiError(
                    409, "reservation_cancelled", "A cancelled reservation cannot be rescheduled."
                )
            self.check_booking(db, value, booking_id)
            db.execute(
                "UPDATE reservations SET room_id = :room_id, date = :date, start = :start, "
                "end = :end, attendees = :attendees WHERE id = :id",
                {**value.model_dump(), "id": booking_id},
            )
            return self.reservation(db, booking_id)
