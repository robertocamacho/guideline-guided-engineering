"""SQLite persistence. All access is serialised by a lock; writes run in one transaction."""

from __future__ import annotations

import json
import os
import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date as _date
from pathlib import Path
from typing import Any

from .errors import ApiError, invalid, reservation_not_found, room_not_found
from .validation import (
    DEFAULT_CLOSING,
    DEFAULT_OPENING,
    WEEKDAYS,
    check_within_opening,
    format_minutes,
    merge_intervals,
    minutes,
)

SCHEMA = """
CREATE TABLE rooms (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    capacity INTEGER NOT NULL
);
CREATE TABLE reservations (
    id TEXT PRIMARY KEY,
    room_id TEXT NOT NULL REFERENCES rooms(id),
    date TEXT NOT NULL,
    start TEXT NOT NULL,
    end TEXT NOT NULL,
    title TEXT NOT NULL,
    attendees INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('active', 'cancelled'))
);
CREATE INDEX reservations_by_day ON reservations(date, room_id, start, id);
CREATE TABLE counters (name TEXT PRIMARY KEY, value INTEGER NOT NULL);
CREATE TABLE schedules (room_id TEXT PRIMARY KEY REFERENCES rooms(id), weekly TEXT NOT NULL);
CREATE TABLE exceptions (
    room_id TEXT NOT NULL REFERENCES rooms(id),
    date TEXT NOT NULL,
    intervals TEXT NOT NULL,
    PRIMARY KEY (room_id, date)
);
"""

SELECT_RESERVATIONS = (
    "SELECT id, room_id, date, start, end, title, attendees, status FROM reservations"
)
DEFAULT_WEEKLY: dict[str, list[dict[str, str]]] = {
    day: [{"start": format_minutes(DEFAULT_OPENING), "end": format_minutes(DEFAULT_CLOSING)}]
    for day in WEEKDAYS
}


def _seed_database(path: Path, seed_file: Path) -> None:
    """Create the database from the seed in a temporary file, then move it into place."""
    seed = json.loads(seed_file.read_text(encoding="utf-8"))
    tmp = path.with_name(path.name + ".tmp")
    tmp.unlink(missing_ok=True)
    conn = sqlite3.connect(tmp)
    try:
        conn.executescript(SCHEMA)
        conn.executemany(
            "INSERT INTO rooms (id, name, capacity) VALUES (:id, :name, :capacity)", seed["rooms"]
        )
        conn.executemany(
            "INSERT INTO reservations (id, room_id, date, start, end, title, attendees, status) "
            "VALUES (:id, :room_id, :date, :start, :end, :title, :attendees, :status)",
            seed["reservations"],
        )
        conn.executemany(
            "INSERT INTO schedules (room_id, weekly) VALUES (?, ?)",
            [(room, json.dumps(weekly)) for room, weekly in seed.get("schedules", {}).items()],
        )
        conn.executemany(
            "INSERT INTO exceptions (room_id, date, intervals) VALUES (?, ?, ?)",
            [
                (room, item["date"], json.dumps(item["intervals"]))
                for room, items in seed.get("exceptions", {}).items()
                for item in items
            ],
        )
        highest = max(
            (int(r["id"].rsplit("-", 1)[-1]) for r in seed["reservations"] if _numeric_id(r["id"])),
            default=0,
        )
        conn.execute("INSERT INTO counters (name, value) VALUES ('reservation', ?)", (highest,))
        conn.commit()
    finally:
        conn.close()
    os.replace(tmp, path)


def _numeric_id(value: str) -> bool:
    return value.rsplit("-", 1)[-1].isdigit()


def _row(cursor: sqlite3.Cursor) -> dict[str, Any] | None:
    row = cursor.fetchone()
    return dict(row) if row is not None else None


class Store:
    def __init__(self, data_dir: Path, seed_file: Path) -> None:
        data_dir.mkdir(parents=True, exist_ok=True)
        path = data_dir / "meeting_rooms.sqlite3"
        if not path.exists():
            _seed_database(path, seed_file)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    # ---- rooms -------------------------------------------------------------------------

    def list_rooms(self) -> list[dict[str, Any]]:
        with self._lock:
            cur = self._conn.execute("SELECT id, name, capacity FROM rooms ORDER BY id")
            return [dict(r) for r in cur.fetchall()]

    def get_room(self, room_id: str, field: str | None = None) -> dict[str, Any]:
        with self._lock:
            room = _row(
                self._conn.execute("SELECT id, name, capacity FROM rooms WHERE id = ?", (room_id,))
            )
        if room is None:
            raise room_not_found(field)
        return room

    def create_room(self, room_id: str, name: str, capacity: int) -> dict[str, Any]:
        with self._lock:
            try:
                self._conn.execute(
                    "INSERT INTO rooms (id, name, capacity) VALUES (?, ?, ?)",
                    (room_id, name, capacity),
                )
            except sqlite3.IntegrityError:
                raise ApiError(
                    409, "room_exists", "A room with this id is already registered.", "id"
                ) from None
        return {"id": room_id, "name": name, "capacity": capacity}

    # ---- schedules and exceptions ------------------------------------------------------

    @contextmanager
    def _transaction(self) -> Iterator[None]:
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                yield
            except BaseException:
                self._conn.execute("ROLLBACK")
                raise
            self._conn.execute("COMMIT")

    def _weekly(self, room_id: str) -> dict[str, list[dict[str, str]]]:
        row = self._conn.execute(
            "SELECT weekly FROM schedules WHERE room_id = ?", (room_id,)
        ).fetchone()
        if row is None:
            return {day: list(items) for day, items in DEFAULT_WEEKLY.items()}
        weekly: dict[str, list[dict[str, str]]] = json.loads(row["weekly"])
        return weekly

    def _effective_opening(self, room_id: str, date: str) -> list[tuple[int, int]]:
        """Merged opening intervals (in minutes) of a room on a date."""
        row = self._conn.execute(
            "SELECT intervals FROM exceptions WHERE room_id = ? AND date = ?", (room_id, date)
        ).fetchone()
        if row is not None:
            items = json.loads(row["intervals"])
        else:
            items = self._weekly(room_id)[WEEKDAYS[_date.fromisoformat(date).weekday()]]
        return merge_intervals([(minutes(i["start"]), minutes(i["end"])) for i in items])

    def get_schedule(self, room_id: str) -> dict[str, Any]:
        with self._lock:
            self.get_room(room_id)
            return {"room_id": room_id, "weekly": self._weekly(room_id)}

    def set_schedule(self, room_id: str, weekly: dict[str, list[dict[str, str]]]) -> dict[str, Any]:
        with self._transaction():
            self.get_room(room_id)
            self._conn.execute(
                "INSERT INTO schedules (room_id, weekly) VALUES (?, ?) "
                "ON CONFLICT(room_id) DO UPDATE SET weekly = excluded.weekly",
                (room_id, json.dumps(weekly)),
            )
            self._ensure_reservations_fit(room_id, None)
        return {"room_id": room_id, "weekly": weekly}

    def list_exceptions(self, room_id: str) -> dict[str, Any]:
        with self._lock:
            self.get_room(room_id)
            rows = self._conn.execute(
                "SELECT date, intervals FROM exceptions WHERE room_id = ? ORDER BY date",
                (room_id,),
            ).fetchall()
        items = [{"date": r["date"], "intervals": json.loads(r["intervals"])} for r in rows]
        return {"room_id": room_id, "exceptions": items}

    def set_exception(
        self, room_id: str, date: str, intervals: list[dict[str, str]]
    ) -> dict[str, Any]:
        with self._transaction():
            self.get_room(room_id)
            self._conn.execute(
                "INSERT INTO exceptions (room_id, date, intervals) VALUES (?, ?, ?) "
                "ON CONFLICT(room_id, date) DO UPDATE SET intervals = excluded.intervals",
                (room_id, date, json.dumps(intervals)),
            )
            self._ensure_reservations_fit(room_id, date)
        return {"date": date, "intervals": intervals}

    def delete_exception(self, room_id: str, date: str) -> None:
        with self._transaction():
            self.get_room(room_id)
            cur = self._conn.execute(
                "DELETE FROM exceptions WHERE room_id = ? AND date = ?", (room_id, date)
            )
            if cur.rowcount == 0:
                raise ApiError(
                    404, "exception_not_found", "The calendar exception does not exist.", None
                )
            self._ensure_reservations_fit(room_id, date)

    def _ensure_reservations_fit(self, room_id: str, date: str | None) -> None:
        """Reject (409) when an active reservation would lie outside the effective opening."""
        sql = "SELECT date, start, end FROM reservations WHERE room_id = ? AND status = 'active'"
        args: list[str] = [room_id]
        if date is not None:
            sql += " AND date = ?"
            args.append(date)
        openings: dict[str, list[tuple[int, int]]] = {}
        for row in self._conn.execute(sql, args).fetchall():
            if row["date"] not in openings:
                openings[row["date"]] = self._effective_opening(room_id, row["date"])
            s, e = minutes(row["start"]), minutes(row["end"])
            if not any(o_start <= s and e <= o_end for o_start, o_end in openings[row["date"]]):
                raise ApiError(
                    409,
                    "opening_conflict",
                    "An active reservation would fall outside the new opening hours.",
                    None,
                )

    # ---- availability ------------------------------------------------------------------

    def available_rooms(
        self, date: str, start: str, end: str, attendees: int
    ) -> list[dict[str, Any]]:
        s, e = minutes(start), minutes(end)
        with self._lock:
            cur = self._conn.execute(
                "SELECT id, name, capacity FROM rooms r WHERE capacity >= ? AND NOT EXISTS ("
                " SELECT 1 FROM reservations x WHERE x.room_id = r.id AND x.date = ?"
                " AND x.status = 'active' AND x.start < ? AND x.end > ?) ORDER BY id",
                (attendees, date, end, start),
            )
            return [
                dict(r)
                for r in cur.fetchall()
                if any(
                    o_start <= s and e <= o_end
                    for o_start, o_end in self._effective_opening(r["id"], date)
                )
            ]

    def free_intervals(self, room_id: str, date: str) -> list[dict[str, str]]:
        with self._lock:
            self.get_room(room_id)
            opening = self._effective_opening(room_id, date)
            cur = self._conn.execute(
                "SELECT start, end FROM reservations WHERE room_id = ? AND date = ? "
                "AND status = 'active' ORDER BY start",
                (room_id, date),
            )
            busy = [(minutes(r["start"]), minutes(r["end"])) for r in cur.fetchall()]
        intervals: list[dict[str, str]] = []
        for o_start, o_end in opening:
            cursor = o_start
            for b_start, b_end in busy:
                if b_end <= cursor or b_start >= o_end:
                    continue
                if b_start > cursor:
                    intervals.append(
                        {"start": format_minutes(cursor), "end": format_minutes(b_start)}
                    )
                cursor = max(cursor, b_end)
            if cursor < o_end:
                intervals.append({"start": format_minutes(cursor), "end": format_minutes(o_end)})
        return intervals

    # ---- reservations ------------------------------------------------------------------

    def list_reservations(self, date: str, room_id: str | None) -> list[dict[str, Any]]:
        with self._lock:
            if room_id is not None:
                self.get_room(room_id, "room_id")
            sql = SELECT_RESERVATIONS + " WHERE date = ?"
            args: list[str] = [date]
            if room_id is not None:
                sql += " AND room_id = ?"
                args.append(room_id)
            cur = self._conn.execute(sql + " ORDER BY room_id, start, id", args)
            return [dict(r) for r in cur.fetchall()]

    def get_reservation(self, reservation_id: str) -> dict[str, Any]:
        with self._lock:
            found = _row(
                self._conn.execute(
                    SELECT_RESERVATIONS + " WHERE id = ?",
                    (reservation_id,),
                )
            )
        if found is None:
            raise reservation_not_found()
        return found

    def create_reservation(self, data: dict[str, Any]) -> dict[str, Any]:
        with self._transaction():
            self._check_rules(data)
            self._conn.execute("UPDATE counters SET value = value + 1 WHERE name = 'reservation'")
            counter = self._conn.execute("SELECT value FROM counters WHERE name = 'reservation'")
            new_id = f"r-{counter.fetchone()[0]:03d}"
            reservation = {"id": new_id, **data, "status": "active"}
            self._conn.execute(
                "INSERT INTO reservations (id, room_id, date, start, end, title, attendees, "
                "status) VALUES (:id, :room_id, :date, :start, :end, :title, :attendees, :status)",
                reservation,
            )
            return reservation

    def _check_rules(self, data: dict[str, Any], ignore_id: str | None = None) -> None:
        """Room, opening hours, duration, capacity and overlap, in this order."""
        room = self.get_room(data["room_id"], "room_id")
        check_within_opening(
            data["start"], data["end"], self._effective_opening(data["room_id"], data["date"])
        )
        if data["attendees"] > room["capacity"]:
            raise ApiError(
                422,
                "capacity_exceeded",
                "The number of attendees exceeds the room capacity.",
                "attendees",
            )
        clash = self._conn.execute(
            "SELECT 1 FROM reservations WHERE room_id = ? AND date = ? AND status = 'active' "
            "AND start < ? AND end > ? AND id != ? LIMIT 1",
            (data["room_id"], data["date"], data["end"], data["start"], ignore_id or ""),
        ).fetchone()
        if clash is not None:
            raise ApiError(
                409,
                "reservation_conflict",
                "The room is already reserved for an overlapping time.",
                None,
            )

    def reschedule_reservation(
        self, reservation_id: str, changes: dict[str, Any]
    ) -> dict[str, Any]:
        with self._transaction():
            current = self.get_reservation(reservation_id)
            if current["status"] != "active":
                raise ApiError(
                    409,
                    "reservation_cancelled",
                    "A cancelled reservation cannot be rescheduled.",
                    None,
                )
            updated = {**current, **changes}
            if minutes(updated["start"]) >= minutes(updated["end"]):
                raise invalid("'end' must be later than 'start'.", "end")
            self._check_rules(updated, reservation_id)
            self._conn.execute(
                "UPDATE reservations SET room_id = :room_id, date = :date, start = :start, "
                "end = :end, attendees = :attendees WHERE id = :id",
                updated,
            )
            return updated

    def cancel_reservation(self, reservation_id: str) -> dict[str, Any]:
        with self._lock:
            self._conn.execute(
                "UPDATE reservations SET status = 'cancelled' WHERE id = ?", (reservation_id,)
            )
            return self.get_reservation(reservation_id)
