"""Same-origin room reservations service. Office times are local wall-clock values."""

import json
import os
import re
import sqlite3
from contextlib import asynccontextmanager, contextmanager
from datetime import date as calendar_date
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

ROOT = Path(__file__).resolve().parents[1]
ROOM_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
TIME = re.compile(r"(?:[01][0-9]|2[0-3]):(?:00|15|30|45)\Z")
DATE = re.compile(r"20[0-9]{2}-[0-9]{2}-[0-9]{2}\Z")
RESERVATION_FIELDS = "id, room_id, date, start, end, title, attendees, status"
WEEKDAYS = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)


def default_weekly():
    return {day: [{"start": "08:00", "end": "20:00"}] for day in WEEKDAYS}


class ApiError(Exception):
    def __init__(self, status, code, message, field=None):
        self.status = status
        self.code = code
        self.message = message
        self.field = field


def invalid(field=None, message="The request body must be valid JSON."):
    raise ApiError(422, "invalid_request", message, field)


def text_field(value, field, maximum):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= maximum:
        invalid(
            field, f"{field} must contain 1 to {maximum} characters after trimming."
        )
    return value.strip()


def room_id(value, field="room_id"):
    if (
        not isinstance(value, str)
        or not 2 <= len(value) <= 32
        or not ROOM_ID.fullmatch(value)
    ):
        invalid(
            field,
            f"{field} must be 2–32 lowercase letters or digits separated by single hyphens.",
        )
    return value


def positive_integer(value, field, maximum=None):
    if type(value) is not int or value < 1 or (maximum is not None and value > maximum):
        limit = (
            f" between 1 and {maximum}" if maximum is not None else " greater than zero"
        )
        invalid(field, f"{field} must be an integer{limit}.")
    return value


def valid_date(value):
    if not isinstance(value, str) or not DATE.fullmatch(value):
        invalid("date", "date must be an ISO date in the years 2000–2099.")
    try:
        calendar_date.fromisoformat(value)
    except ValueError:
        invalid("date", "date must be a real calendar date.")
    return value


def valid_time(value, field):
    if not isinstance(value, str) or not TIME.fullmatch(value):
        invalid(field, f"{field} must be HH:MM in 15-minute increments.")
    return value


def interval(start, end):
    valid_time(start, "start")
    valid_time(end, "end")
    if start >= end:
        invalid("end", "end must be later than start on the same date.")


def opening_hours(start, end):
    def minutes(value):
        return int(value[:2]) * 60 + int(value[3:])

    duration = minutes(end) - minutes(start)
    if start < "06:00" or end > "22:00" or not 15 <= duration <= 240:
        raise ApiError(
            422,
            "outside_opening_hours",
            "Bookings must be within 06:00–22:00 and last 15 minutes to 4 hours.",
            "end",
        )


def query(request, required=(), optional=()):
    result = {}
    for key, value in request.query_params.multi_items():
        if key not in (*required, *optional) or key in result or not value:
            invalid(key, f"{key} is unknown, repeated, or empty.")
        result[key] = value
    for key in required:
        if key not in result:
            invalid(key, f"{key} is required.")
    return result


async def body(request, fields, allow_empty=False, partial=False, nested_field=None):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                invalid(nested_field or key, f"{key} must not be repeated.")
            result[key] = value
        return result

    raw = await request.body()
    if not raw and allow_empty:
        return {}
    if (
        request.headers.get("content-type", "").split(";")[0].strip().lower()
        != "application/json"
    ):
        invalid(None, "The request body must use application/json.")
    try:
        result = json.loads(
            raw, object_pairs_hook=pairs, parse_constant=lambda _: invalid()
        )
    except (ValueError, UnicodeDecodeError, RecursionError):
        invalid()
    if not isinstance(result, dict):
        invalid()
    for key in result:
        if key not in fields:
            invalid(key, f"{key} is not an accepted field.")
    if partial and not result:
        invalid(None, "At least one rescheduling field is required.")
    for key in fields:
        if not partial and key not in result:
            invalid(key, f"{key} is required.")
    return result


def valid_intervals(values, field):
    if not isinstance(values, list):
        invalid(field, "Opening intervals must be a list.")
    previous_end = "06:00"
    for item in values:
        if (
            not isinstance(item, dict)
            or set(item) != {"start", "end"}
            or any(
                not isinstance(item[k], str) or not TIME.fullmatch(item[k])
                for k in ("start", "end")
            )
            or not "06:00" <= item["start"] < item["end"] <= "22:00"
            or item["start"] < previous_end
        ):
            invalid(
                field,
                "Opening intervals must be ordered, non-overlapping quarter-hour intervals within 06:00–22:00.",
            )
        previous_end = item["end"]
    return values


def valid_weekly(value):
    if not isinstance(value, dict) or set(value) != set(WEEKDAYS):
        invalid(
            "weekly", "The weekly schedule must contain exactly all seven weekdays."
        )
    return {day: valid_intervals(value[day], "weekly") for day in WEEKDAYS}


def merge_touching(values):
    merged = []
    for item in values:
        if merged and merged[-1]["end"] == item["start"]:
            merged[-1]["end"] = item["end"]
        else:
            merged.append(dict(item))
    return merged


def get_weekly(db, room):
    row = db.execute(
        "SELECT weekly FROM schedules WHERE room_id = ?", (room,)
    ).fetchone()
    return json.loads(row[0]) if row else default_weekly()


def effective_opening(db, room, day):
    exception = db.execute(
        "SELECT intervals FROM exceptions WHERE room_id = ? AND date = ?", (room, day)
    ).fetchone()
    values = (
        json.loads(exception[0])
        if exception
        else get_weekly(db, room)[WEEKDAYS[calendar_date.fromisoformat(day).weekday()]]
    )
    return merge_touching(values)


def contains(openings, start, end):
    return any(item["start"] <= start and end <= item["end"] for item in openings)


def check_opening_conflicts(db, room):
    for reservation in db.execute(
        "SELECT date, start, end FROM reservations WHERE room_id = ? AND status = 'active'",
        (room,),
    ):
        if not contains(
            effective_opening(db, room, reservation["date"]),
            reservation["start"],
            reservation["end"],
        ):
            raise ApiError(
                409,
                "opening_conflict",
                "The opening change would leave an active reservation outside opening hours.",
            )


def validate_reservation_fields(values):
    if "room_id" in values:
        room_id(values["room_id"])
    if "date" in values:
        valid_date(values["date"])
    for key in ("start", "end"):
        if key in values:
            valid_time(values[key], key)
    if "start" in values and "end" in values:
        interval(values["start"], values["end"])
    if "attendees" in values:
        positive_integer(values["attendees"], "attendees")


def check_booking(db, values, exclude_id=None):
    opening_hours(values["start"], values["end"])
    room = get_room(db, values["room_id"], "room_id")
    if values["attendees"] > room["capacity"]:
        raise ApiError(
            422,
            "capacity_exceeded",
            "The number of attendees exceeds this room's capacity.",
            "attendees",
        )
    if not contains(
        effective_opening(db, values["room_id"], values["date"]),
        values["start"],
        values["end"],
    ):
        raise ApiError(
            422,
            "outside_opening_hours",
            "The reservation must lie entirely within this room's opening hours on the selected date.",
            "end",
        )
    if db.execute(
        """SELECT 1 FROM reservations WHERE room_id = :room_id AND date = :date
        AND status = 'active' AND start < :end AND end > :start
        AND (:exclude_id IS NULL OR id != :exclude_id)""",
        {**values, "exclude_id": exclude_id},
    ).fetchone():
        raise ApiError(
            409,
            "reservation_conflict",
            "This room is already booked during the requested time.",
        )


@contextmanager
def connection(app, write=False):
    db = sqlite3.connect(app.state.database, timeout=30)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        if write:
            # Serialize conflict checking and mutation across threads and processes.
            db.execute("BEGIN IMMEDIATE")
        yield db
        if write:
            db.commit()
    except BaseException:
        if write:
            db.rollback()
        raise
    finally:
        db.close()


def initialize(app):
    app.state.database.parent.mkdir(parents=True, exist_ok=True)
    with connection(app, write=True) as db:
        # A transactionally created schema marker prevents reseeding an existing DB.
        exists = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='metadata'"
        ).fetchone()
        if exists:
            tables = {
                row[0]
                for row in db.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                )
            }
            if not {"schedules", "exceptions"} <= tables:
                raise RuntimeError(
                    "This database uses the previous schema. Stop the app and reset DATA_DIR to load the new seed."
                )
            return
        db.execute(
            "CREATE TABLE rooms (id TEXT PRIMARY KEY, name TEXT NOT NULL, capacity INTEGER NOT NULL CHECK(capacity BETWEEN 1 AND 200))"
        )
        db.execute("""CREATE TABLE reservations (
            id TEXT PRIMARY KEY, room_id TEXT NOT NULL REFERENCES rooms(id),
            date TEXT NOT NULL, start TEXT NOT NULL, end TEXT NOT NULL,
            title TEXT NOT NULL, attendees INTEGER NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('active', 'cancelled'))
        )""")
        db.execute(
            "CREATE INDEX reservation_schedule ON reservations(room_id, date, status, start, end)"
        )
        db.execute(
            "CREATE TABLE metadata (key TEXT PRIMARY KEY, value INTEGER NOT NULL)"
        )
        db.execute(
            "CREATE TABLE schedules (room_id TEXT PRIMARY KEY REFERENCES rooms(id), weekly TEXT NOT NULL)"
        )
        db.execute(
            "CREATE TABLE exceptions (room_id TEXT NOT NULL REFERENCES rooms(id), date TEXT NOT NULL, intervals TEXT NOT NULL, PRIMARY KEY(room_id, date))"
        )
        seed = json.loads((ROOT / "fixtures/seed.json").read_text())
        db.executemany(
            "INSERT INTO rooms VALUES (:id, :name, :capacity)", seed["rooms"]
        )
        db.executemany(
            "INSERT INTO reservations VALUES (:id, :room_id, :date, :start, :end, :title, :attendees, :status)",
            seed["reservations"],
        )
        db.executemany(
            "INSERT INTO schedules VALUES (?, ?)",
            [
                (room, json.dumps(weekly))
                for room, weekly in seed.get("schedules", {}).items()
            ],
        )
        db.executemany(
            "INSERT INTO exceptions VALUES (?, ?, ?)",
            [
                (room, item["date"], json.dumps(item["intervals"]))
                for room, items in seed.get("exceptions", {}).items()
                for item in items
            ],
        )
        db.execute("INSERT INTO metadata VALUES ('next_reservation', 1)")


def get_room(db, value, field=None):
    row = db.execute(
        "SELECT id, name, capacity FROM rooms WHERE id = ?", (value,)
    ).fetchone()
    if row is None:
        raise ApiError(
            404, "room_not_found", "The requested room does not exist.", field
        )
    return dict(row)


def get_reservation(db, value):
    row = db.execute(
        f"SELECT {RESERVATION_FIELDS} FROM reservations WHERE id = ?", (value,)
    ).fetchone()
    if row is None:
        raise ApiError(
            404, "reservation_not_found", "The requested reservation does not exist."
        )
    return dict(row)


def create_app(data_dir=None):
    @asynccontextmanager
    async def lifespan(app):
        initialize(app)
        yield

    app = FastAPI(
        title="Office rooms",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.state.database = (
        Path(data_dir or os.environ.get("DATA_DIR", ROOT / "data")).resolve()
        / "rooms.sqlite3"
    )

    @app.exception_handler(ApiError)
    async def api_error(request, exc):
        return JSONResponse(
            status_code=exc.status,
            content={
                "error": {"code": exc.code, "message": exc.message, "field": exc.field}
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        return await api_error(
            request, ApiError(422, "invalid_request", "The request is invalid.")
        )

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        return await api_error(
            request,
            ApiError(
                exc.status_code,
                "not_found" if exc.status_code == 404 else "invalid_request",
                "The requested endpoint is unavailable.",
            ),
        )

    @app.get("/api/rooms")
    def rooms(request: Request):
        query(request)
        with connection(app) as db:
            return {
                "rooms": [
                    dict(row)
                    for row in db.execute(
                        "SELECT id, name, capacity FROM rooms ORDER BY id"
                    )
                ]
            }

    @app.get("/api/rooms/{room_id}")
    def room_detail(room_id: str, request: Request):
        query(request)
        with connection(app) as db:
            return get_room(db, room_id)

    @app.post("/api/rooms", status_code=201)
    async def register_room(request: Request):
        query(request)
        values = await body(request, ("id", "name", "capacity"))
        values["id"] = room_id(values["id"], "id")
        values["name"] = text_field(values["name"], "name", 80)
        positive_integer(values["capacity"], "capacity", 200)
        with connection(app, write=True) as db:
            if db.execute(
                "SELECT 1 FROM rooms WHERE id = ?", (values["id"],)
            ).fetchone():
                raise ApiError(
                    409, "room_exists", "This room ID is already registered.", "id"
                )
            db.execute("INSERT INTO rooms VALUES (:id, :name, :capacity)", values)
        return values

    @app.get("/api/availability")
    def availability(request: Request):
        values = query(request, ("date", "start", "end", "attendees"))
        valid_date(values["date"])
        interval(values["start"], values["end"])
        if not re.fullmatch(r"[+-]?[0-9]+", values["attendees"]):
            invalid("attendees", "attendees must be an integer greater than zero.")
        try:
            parsed_attendees = int(values["attendees"])
        except ValueError:
            invalid("attendees", "attendees must be a valid integer greater than zero.")
        values["attendees"] = positive_integer(parsed_attendees, "attendees")
        opening_hours(values["start"], values["end"])
        with connection(app) as db:
            available = db.execute(
                """SELECT id, name, capacity FROM rooms WHERE NOT EXISTS (
                SELECT 1 FROM reservations WHERE reservations.room_id = rooms.id
                AND date = :date AND status = 'active' AND start < :end AND end > :start
            ) ORDER BY id""",
                {key: values[key] for key in ("date", "start", "end")},
            )
            return {
                **values,
                "rooms": [
                    dict(row)
                    for row in available
                    if row["capacity"] >= values["attendees"]
                    and contains(
                        effective_opening(db, row["id"], values["date"]),
                        values["start"],
                        values["end"],
                    )
                ],
            }

    @app.get("/api/rooms/{room_id}/free-intervals")
    def free_intervals(room_id: str, request: Request):
        values = query(request, ("date",))
        valid_date(values["date"])
        with connection(app) as db:
            get_room(db, room_id)
            occupied = db.execute(
                "SELECT start, end FROM reservations WHERE room_id = ? AND date = ? AND status = 'active' ORDER BY start",
                (room_id, values["date"]),
            ).fetchall()
            free = []
            for opening in effective_opening(db, room_id, values["date"]):
                cursor = opening["start"]
                for reservation in occupied:
                    if (
                        reservation["end"] <= cursor
                        or reservation["start"] >= opening["end"]
                    ):
                        continue
                    if cursor < reservation["start"]:
                        free.append({"start": cursor, "end": reservation["start"]})
                    cursor = max(cursor, reservation["end"])
                if cursor < opening["end"]:
                    free.append({"start": cursor, "end": opening["end"]})
            return {"room_id": room_id, "date": values["date"], "intervals": free}

    @app.get("/api/rooms/{room_id}/schedule")
    def schedule(room_id: str, request: Request):
        query(request)
        with connection(app) as db:
            get_room(db, room_id)
            return {"room_id": room_id, "weekly": get_weekly(db, room_id)}

    @app.put("/api/rooms/{room_id}/schedule")
    async def save_schedule(room_id: str, request: Request):
        query(request)
        values = await body(request, ("weekly",), nested_field="weekly")
        weekly = valid_weekly(values["weekly"])
        with connection(app, write=True) as db:
            get_room(db, room_id)
            db.execute(
                "INSERT INTO schedules VALUES (?, ?) ON CONFLICT(room_id) DO UPDATE SET weekly = excluded.weekly",
                (room_id, json.dumps(weekly)),
            )
            # Checking inside the transaction also sees the proposed value. A conflict rolls it back.
            check_opening_conflicts(db, room_id)
        return {"room_id": room_id, "weekly": weekly}

    @app.get("/api/rooms/{room_id}/exceptions")
    def exceptions(room_id: str, request: Request):
        query(request)
        with connection(app) as db:
            get_room(db, room_id)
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

    @app.put("/api/rooms/{room_id}/exceptions/{date}")
    async def save_exception(room_id: str, date: str, request: Request):
        query(request)
        valid_date(date)
        values = await body(request, ("intervals",), nested_field="intervals")
        intervals = valid_intervals(values["intervals"], "intervals")
        with connection(app, write=True) as db:
            get_room(db, room_id)
            db.execute(
                "INSERT INTO exceptions VALUES (?, ?, ?) ON CONFLICT(room_id, date) DO UPDATE SET intervals = excluded.intervals",
                (room_id, date, json.dumps(intervals)),
            )
            check_opening_conflicts(db, room_id)
        return {"date": date, "intervals": intervals}

    @app.delete("/api/rooms/{room_id}/exceptions/{date}", status_code=204)
    def delete_exception(room_id: str, date: str, request: Request):
        query(request)
        valid_date(date)
        with connection(app, write=True) as db:
            get_room(db, room_id)
            if not db.execute(
                "DELETE FROM exceptions WHERE room_id = ? AND date = ?", (room_id, date)
            ).rowcount:
                raise ApiError(
                    404,
                    "exception_not_found",
                    "The requested calendar exception does not exist.",
                )
            check_opening_conflicts(db, room_id)
        return Response(status_code=204)

    @app.get("/api/reservations")
    def reservations(request: Request):
        values = query(request, ("date",), ("room_id",))
        valid_date(values["date"])
        if "room_id" in values:
            room_id(values["room_id"])
        with connection(app) as db:
            if "room_id" in values:
                get_room(db, values["room_id"], "room_id")
            sql = f"SELECT {RESERVATION_FIELDS} FROM reservations WHERE date = :date"
            if "room_id" in values:
                sql += " AND room_id = :room_id"
            return {
                "reservations": [
                    dict(row)
                    for row in db.execute(sql + " ORDER BY room_id, start, id", values)
                ]
            }

    @app.get("/api/reservations/{reservation_id}")
    def reservation_detail(reservation_id: str, request: Request):
        query(request)
        with connection(app) as db:
            return get_reservation(db, reservation_id)

    @app.post("/api/reservations", status_code=201)
    async def book(request: Request):
        query(request)
        values = await body(
            request, ("room_id", "date", "start", "end", "title", "attendees")
        )
        validate_reservation_fields(values)
        values["title"] = text_field(values["title"], "title", 120)
        with connection(app, write=True) as db:
            check_booking(db, values)
            # The counter is persistent and advances only with a committed reservation.
            while True:
                counter = db.execute(
                    "SELECT value FROM metadata WHERE key = 'next_reservation'"
                ).fetchone()[0]
                db.execute(
                    "UPDATE metadata SET value = value + 1 WHERE key = 'next_reservation'"
                )
                new_id = f"booking-{counter}"
                if not db.execute(
                    "SELECT 1 FROM reservations WHERE id = ?", (new_id,)
                ).fetchone():
                    break
            values.update(id=new_id, status="active")
            db.execute(
                "INSERT INTO reservations VALUES (:id, :room_id, :date, :start, :end, :title, :attendees, :status)",
                values,
            )
        return values

    @app.patch("/api/reservations/{reservation_id}")
    async def reschedule(reservation_id: str, request: Request):
        query(request)
        changes = await body(
            request, ("room_id", "date", "start", "end", "attendees"), partial=True
        )
        validate_reservation_fields(changes)
        with connection(app, write=True) as db:
            previous = get_reservation(db, reservation_id)
            values = {**previous, **changes}
            validate_reservation_fields(values)
            if previous["status"] == "cancelled":
                raise ApiError(
                    409,
                    "reservation_cancelled",
                    "A cancelled reservation cannot be rescheduled.",
                )
            check_booking(db, values, reservation_id)
            db.execute(
                """UPDATE reservations SET room_id = :room_id, date = :date,
                start = :start, end = :end, attendees = :attendees WHERE id = :id""",
                values,
            )
        return values

    @app.post("/api/reservations/{reservation_id}/cancel")
    async def cancel(reservation_id: str, request: Request):
        query(request)
        await body(request, (), allow_empty=True)
        with connection(app, write=True) as db:
            result = get_reservation(db, reservation_id)
            if result["status"] == "active":
                db.execute(
                    "UPDATE reservations SET status = 'cancelled' WHERE id = ?",
                    (reservation_id,),
                )
            result["status"] = "cancelled"
            return result

    build = ROOT / "frontend/dist"
    if (build / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=build / "assets"), name="assets")

    @app.get("/")
    def index():
        return FileResponse(build / "index.html")

    return app


app = create_app()
