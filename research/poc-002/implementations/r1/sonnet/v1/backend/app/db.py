"""SQLite persistence: schema, seeding and all queries."""
from __future__ import annotations

import json
import os
import sqlite3
import threading
from pathlib import Path

from . import errors
from .validation import CLOSE_MIN, OPEN_MIN, WEEKDAYS, check_hours, fmt, merge_intervals, minutes, weekday_of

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
    "end" TEXT NOT NULL,
    title TEXT NOT NULL,
    attendees INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('active', 'cancelled'))
);
CREATE INDEX reservations_by_day ON reservations(date, room_id, start);
CREATE TABLE meta (key TEXT PRIMARY KEY, value INTEGER NOT NULL);
"""

# Added by the schedule feature; also created (empty) in databases made by an older version.
SCHEDULE_SCHEMA = """
CREATE TABLE IF NOT EXISTS schedules (
    room_id TEXT PRIMARY KEY REFERENCES rooms(id),
    weekly TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS exceptions (
    room_id TEXT NOT NULL REFERENCES rooms(id),
    date TEXT NOT NULL,
    intervals TEXT NOT NULL,
    PRIMARY KEY (room_id, date)
);
"""


def default_weekly() -> dict:
    return {d: [{"start": fmt(OPEN_MIN), "end": fmt(CLOSE_MIN)}] for d in WEEKDAYS}

RES_COLS = 'id, room_id, date, start, "end", title, attendees, status'


def _room(row) -> dict:
    return {"id": row[0], "name": row[1], "capacity": row[2]}


def _res(row) -> dict:
    return {
        "id": row[0], "room_id": row[1], "date": row[2], "start": row[3],
        "end": row[4], "title": row[5], "attendees": row[6], "status": row[7],
    }


class Store:
    def __init__(self, data_dir: Path, seed_path: Path):
        self.data_dir = Path(data_dir)
        self.seed_path = Path(seed_path)
        self.path = self.data_dir / "reservations.sqlite3"
        self._lock = threading.Lock()
        self.data_dir.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._initialise()
        else:
            conn = sqlite3.connect(self.path, timeout=30)
            try:
                conn.executescript(SCHEDULE_SCHEMA)
            finally:
                conn.close()

    # -- setup -------------------------------------------------------------
    def _initialise(self) -> None:
        tmp = self.path.with_name(self.path.name + ".tmp")
        for leftover in (tmp, Path(str(tmp) + "-journal")):
            if leftover.exists():
                leftover.unlink()
        seed = json.loads(self.seed_path.read_text(encoding="utf-8"))
        conn = sqlite3.connect(tmp)
        try:
            conn.executescript(SCHEMA + SCHEDULE_SCHEMA)
            conn.executemany(
                "INSERT INTO rooms (id, name, capacity) VALUES (?, ?, ?)",
                [(r["id"], r["name"], r["capacity"]) for r in seed.get("rooms", [])],
            )
            conn.executemany(
                f"INSERT INTO reservations ({RES_COLS}) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    (r["id"], r["room_id"], r["date"], r["start"], r["end"],
                     r["title"], r["attendees"], r["status"])
                    for r in seed.get("reservations", [])
                ],
            )
            conn.executemany(
                "INSERT INTO schedules (room_id, weekly) VALUES (?, ?)",
                [(rid, json.dumps(w)) for rid, w in seed.get("schedules", {}).items()],
            )
            conn.executemany(
                "INSERT INTO exceptions (room_id, date, intervals) VALUES (?, ?, ?)",
                [
                    (rid, ex["date"], json.dumps(ex["intervals"]))
                    for rid, exs in seed.get("exceptions", {}).items() for ex in exs
                ],
            )
            highest = 0
            for r in seed.get("reservations", []):
                tail = r["id"].rsplit("-", 1)[-1]
                if tail.isdigit():
                    highest = max(highest, int(tail))
            conn.execute("INSERT INTO meta (key, value) VALUES ('next_reservation', ?)", (highest + 1,))
            conn.commit()
        finally:
            conn.close()
        os.replace(tmp, self.path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # -- rooms -------------------------------------------------------------
    def list_rooms(self) -> list[dict]:
        with self._lock:
            conn = self._connect()
            try:
                return [_room(r) for r in conn.execute("SELECT id, name, capacity FROM rooms ORDER BY id")]
            finally:
                conn.close()

    def get_room(self, room_id: str) -> dict | None:
        with self._lock:
            conn = self._connect()
            try:
                return self._get_room(conn, room_id)
            finally:
                conn.close()

    @staticmethod
    def _get_room(conn, room_id: str) -> dict | None:
        row = conn.execute("SELECT id, name, capacity FROM rooms WHERE id = ?", (room_id,)).fetchone()
        return _room(row) if row else None

    def create_room(self, room: dict) -> dict:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute("BEGIN IMMEDIATE")
                if self._get_room(conn, room["id"]):
                    conn.execute("ROLLBACK")
                    raise errors.room_exists()
                conn.execute(
                    "INSERT INTO rooms (id, name, capacity) VALUES (?, ?, ?)",
                    (room["id"], room["name"], room["capacity"]),
                )
                conn.execute("COMMIT")
                return room
            finally:
                conn.close()

    # -- opening hours ---------------------------------------------------------
    @staticmethod
    def _weekly(conn, room_id: str) -> dict:
        row = conn.execute("SELECT weekly FROM schedules WHERE room_id = ?", (room_id,)).fetchone()
        return json.loads(row[0]) if row else default_weekly()

    @staticmethod
    def _exception(conn, room_id: str, date: str) -> list[dict] | None:
        row = conn.execute(
            "SELECT intervals FROM exceptions WHERE room_id = ? AND date = ?", (room_id, date)
        ).fetchone()
        return json.loads(row[0]) if row else None

    def _opening(self, conn, room_id: str, date: str) -> list[tuple[int, int]]:
        """Merged effective opening intervals (minutes) of a room on a date."""
        exc = self._exception(conn, room_id, date)
        if exc is None:
            exc = self._weekly(conn, room_id).get(weekday_of(date), [])
        return merge_intervals(exc)

    def _check_active_fit(self, conn, room_id: str, weekly: dict | None = None,
                          exc_date: str | None = None, exc: list[dict] | None | bool = False) -> None:
        """Raises opening_conflict if an active reservation would fall outside the opening hours.

        `weekly` overrides the stored weekly schedule; `exc_date`/`exc` override one date's
        exception (exc None = no exception on that date).
        """
        sql = 'SELECT date, start, "end" FROM reservations WHERE room_id = ? AND status = \'active\''
        args: list = [room_id]
        if exc_date is not None:
            sql += " AND date = ?"
            args.append(exc_date)
        if weekly is None:
            weekly = self._weekly(conn, room_id)
        cache: dict[str, list[tuple[int, int]]] = {}
        for date, start, end in conn.execute(sql, args).fetchall():
            if date not in cache:
                if exc_date == date and exc is not False:
                    use = exc
                else:
                    use = self._exception(conn, room_id, date)
                if use is None:
                    use = weekly.get(weekday_of(date), [])
                cache[date] = merge_intervals(use)
            s_, e_ = minutes(start), minutes(end)
            if not any(lo <= s_ and e_ <= hi for lo, hi in cache[date]):
                raise errors.opening_conflict()

    def get_schedule(self, room_id: str) -> dict | None:
        with self._lock:
            conn = self._connect()
            try:
                if not self._get_room(conn, room_id):
                    return None
                return {"room_id": room_id, "weekly": self._weekly(conn, room_id)}
            finally:
                conn.close()

    def _write_tx(self, room_id: str, fn):
        """Runs fn(conn) inside an immediate transaction for an existing room; None if unknown room."""
        with self._lock:
            conn = self._connect()
            try:
                conn.execute("BEGIN IMMEDIATE")
                try:
                    if not self._get_room(conn, room_id):
                        raise errors.room_not_found()
                    result = fn(conn)
                    conn.execute("COMMIT")
                    return result
                except BaseException:
                    if conn.in_transaction:
                        conn.execute("ROLLBACK")
                    raise
            finally:
                conn.close()

    def put_schedule(self, room_id: str, weekly: dict) -> dict:
        def fn(conn):
            self._check_active_fit(conn, room_id, weekly=weekly)
            conn.execute(
                "INSERT INTO schedules (room_id, weekly) VALUES (?, ?) "
                "ON CONFLICT(room_id) DO UPDATE SET weekly = excluded.weekly",
                (room_id, json.dumps(weekly)),
            )
            return {"room_id": room_id, "weekly": weekly}
        return self._write_tx(room_id, fn)

    def list_exceptions(self, room_id: str) -> dict | None:
        with self._lock:
            conn = self._connect()
            try:
                if not self._get_room(conn, room_id):
                    return None
                rows = conn.execute(
                    "SELECT date, intervals FROM exceptions WHERE room_id = ? ORDER BY date", (room_id,)
                ).fetchall()
                return {"room_id": room_id,
                        "exceptions": [{"date": d, "intervals": json.loads(i)} for d, i in rows]}
            finally:
                conn.close()

    def put_exception(self, room_id: str, date: str, intervals: list[dict]) -> dict:
        def fn(conn):
            self._check_active_fit(conn, room_id, exc_date=date, exc=intervals)
            conn.execute(
                "INSERT INTO exceptions (room_id, date, intervals) VALUES (?, ?, ?) "
                "ON CONFLICT(room_id, date) DO UPDATE SET intervals = excluded.intervals",
                (room_id, date, json.dumps(intervals)),
            )
            return {"date": date, "intervals": intervals}
        return self._write_tx(room_id, fn)

    def delete_exception(self, room_id: str, date: str) -> None:
        def fn(conn):
            if self._exception(conn, room_id, date) is None:
                raise errors.exception_not_found()
            self._check_active_fit(conn, room_id, exc_date=date, exc=None)
            conn.execute("DELETE FROM exceptions WHERE room_id = ? AND date = ?", (room_id, date))
        self._write_tx(room_id, fn)

    # -- availability --------------------------------------------------------
    def available_rooms(self, date: str, start: str, end: str, attendees: int) -> list[dict]:
        s_, e_ = minutes(start), minutes(end)
        with self._lock:
            conn = self._connect()
            try:
                rows = conn.execute(
                    """SELECT id, name, capacity FROM rooms
                       WHERE capacity >= ?
                         AND NOT EXISTS (
                           SELECT 1 FROM reservations r
                           WHERE r.room_id = rooms.id AND r.date = ? AND r.status = 'active'
                             AND r.start < ? AND r."end" > ?)
                       ORDER BY id""",
                    (attendees, date, end, start),
                ).fetchall()
                return [
                    _room(r) for r in rows
                    if any(lo <= s_ and e_ <= hi for lo, hi in self._opening(conn, r[0], date))
                ]
            finally:
                conn.close()

    def free_intervals(self, room_id: str, date: str) -> list[dict] | None:
        with self._lock:
            conn = self._connect()
            try:
                if not self._get_room(conn, room_id):
                    return None
                opening = self._opening(conn, room_id, date)
                booked = conn.execute(
                    """SELECT start, "end" FROM reservations
                       WHERE room_id = ? AND date = ? AND status = 'active' ORDER BY start""",
                    (room_id, date),
                ).fetchall()
            finally:
                conn.close()
        busy = merge_intervals([{"start": s, "end": e} for s, e in booked])
        out: list[dict] = []
        for lo, hi in opening:
            cursor = lo
            for bs, be in busy:
                if be <= cursor or bs >= hi:
                    continue
                if bs > cursor:
                    out.append({"start": fmt(cursor), "end": fmt(bs)})
                cursor = max(cursor, be)
            if cursor < hi:
                out.append({"start": fmt(cursor), "end": fmt(hi)})
        return out

    # -- reservations --------------------------------------------------------
    def list_reservations(self, date: str, room_id: str | None) -> list[dict]:
        sql = f"SELECT {RES_COLS} FROM reservations WHERE date = ?"
        args: list = [date]
        if room_id is not None:
            sql += " AND room_id = ?"
            args.append(room_id)
        sql += " ORDER BY room_id, start, id"
        with self._lock:
            conn = self._connect()
            try:
                return [_res(r) for r in conn.execute(sql, args)]
            finally:
                conn.close()

    def get_reservation(self, reservation_id: str) -> dict | None:
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    f"SELECT {RES_COLS} FROM reservations WHERE id = ?", (reservation_id,)
                ).fetchone()
                return _res(row) if row else None
            finally:
                conn.close()

    def create_reservation(self, data: dict) -> dict:
        """Check room, capacity and overlap and insert atomically.

        Raises ApiError; hours/format checks are done by the caller beforehand.
        """
        with self._lock:
            conn = self._connect()
            try:
                conn.execute("BEGIN IMMEDIATE")
                try:
                    room = self._get_room(conn, data["room_id"])
                    if room is None:
                        raise errors.room_not_found("room_id")
                    check_hours(data["start"], data["end"], self._opening(conn, data["room_id"], data["date"]))
                    if data["attendees"] > room["capacity"]:
                        raise errors.capacity_exceeded()
                    clash = conn.execute(
                        """SELECT 1 FROM reservations
                           WHERE room_id = ? AND date = ? AND status = 'active'
                             AND start < ? AND "end" > ?""",
                        (data["room_id"], data["date"], data["end"], data["start"]),
                    ).fetchone()
                    if clash:
                        raise errors.conflict()
                    seq = conn.execute("SELECT value FROM meta WHERE key = 'next_reservation'").fetchone()[0]
                    conn.execute("UPDATE meta SET value = ? WHERE key = 'next_reservation'", (seq + 1,))
                    res = {"id": f"r-{seq:03d}", **data, "status": "active"}
                    conn.execute(
                        f"INSERT INTO reservations ({RES_COLS}) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (res["id"], res["room_id"], res["date"], res["start"], res["end"],
                         res["title"], res["attendees"], res["status"]),
                    )
                    conn.execute("COMMIT")
                    return res
                except BaseException:
                    if conn.in_transaction:
                        conn.execute("ROLLBACK")
                    raise
            finally:
                conn.close()

    def cancel_reservation(self, reservation_id: str) -> dict | None:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute("BEGIN IMMEDIATE")
                row = conn.execute(
                    f"SELECT {RES_COLS} FROM reservations WHERE id = ?", (reservation_id,)
                ).fetchone()
                if row is None:
                    conn.execute("ROLLBACK")
                    return None
                conn.execute("UPDATE reservations SET status = 'cancelled' WHERE id = ?", (reservation_id,))
                conn.execute("COMMIT")
                res = _res(row)
                res["status"] = "cancelled"
                return res
            finally:
                conn.close()

    def reschedule_reservation(self, reservation_id: str, changes: dict) -> dict | None:
        """Applies validated changes atomically with every rule of a new reservation."""
        with self._lock:
            conn = self._connect()
            try:
                conn.execute("BEGIN IMMEDIATE")
                try:
                    row = conn.execute(
                        f"SELECT {RES_COLS} FROM reservations WHERE id = ?", (reservation_id,)
                    ).fetchone()
                    if row is None:
                        raise errors.reservation_not_found()
                    res = _res(row)
                    if res["status"] != "active":
                        raise errors.reservation_cancelled()
                    new = {**res, **changes}
                    room = self._get_room(conn, new["room_id"])
                    if room is None:
                        raise errors.room_not_found("room_id")
                    if minutes(new["start"]) >= minutes(new["end"]):
                        raise errors.invalid("End time must be after start time.", "end")
                    check_hours(new["start"], new["end"], self._opening(conn, new["room_id"], new["date"]))
                    if new["attendees"] > room["capacity"]:
                        raise errors.capacity_exceeded()
                    clash = conn.execute(
                        """SELECT 1 FROM reservations
                           WHERE room_id = ? AND date = ? AND status = 'active' AND id != ?
                             AND start < ? AND "end" > ?""",
                        (new["room_id"], new["date"], reservation_id, new["end"], new["start"]),
                    ).fetchone()
                    if clash:
                        raise errors.conflict()
                    conn.execute(
                        'UPDATE reservations SET room_id = ?, date = ?, start = ?, "end" = ?, attendees = ? WHERE id = ?',
                        (new["room_id"], new["date"], new["start"], new["end"], new["attendees"], reservation_id),
                    )
                    conn.execute("COMMIT")
                    return new
                except BaseException:
                    if conn.in_transaction:
                        conn.execute("ROLLBACK")
                    raise
            finally:
                conn.close()
