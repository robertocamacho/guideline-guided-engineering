"""FastAPI application: JSON API under /api and the built UI at /."""
from __future__ import annotations

import json
import os
from pathlib import Path

from fastapi import APIRouter, FastAPI, Request
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import errors, validation as v
from .db import Store
from .errors import ApiError

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SEED = ROOT / "fixtures" / "seed.json"
DEFAULT_STATIC = ROOT / "frontend" / "dist"


async def read_json(request: Request, allow_empty: bool = False):
    raw = await request.body()
    if allow_empty and not raw.strip():
        return {}
    try:
        return json.loads(raw.decode("utf-8"))
    except (ValueError, RecursionError):
        raise errors.invalid("The request body is not valid JSON.", None)


def build_router(store: Store) -> APIRouter:
    api = APIRouter(prefix="/api")

    def query(request: Request, allowed: set[str], required: set[str]) -> dict[str, str]:
        return v.query_params(request.query_params.multi_items(), allowed, required)

    @api.get("/rooms")
    def list_rooms(request: Request):
        query(request, set(), set())
        return {"rooms": store.list_rooms()}

    @api.get("/rooms/{room_id}")
    def get_room(room_id: str, request: Request):
        query(request, set(), set())
        room = store.get_room(room_id)
        if room is None:
            raise errors.room_not_found()
        return room

    @api.post("/rooms", status_code=201)
    async def create_room(request: Request):
        body = v.check_body(await read_json(request), {"id", "name", "capacity"}, {"id", "name", "capacity"})
        room = {
            "id": v.parse_room_id(body["id"], "id"),
            "name": v.parse_text(body["name"], "name", 80),
            "capacity": v.parse_int_body(body["capacity"], "capacity", 1, 200),
        }
        return store.create_room(room)

    @api.get("/availability")
    def availability(request: Request):
        q = query(request, {"date", "start", "end", "attendees"}, {"date", "start", "end", "attendees"})
        date = v.parse_date(q["date"], "date")
        start = v.parse_time(q["start"], "start")
        end = v.parse_time(q["end"], "end")
        attendees = v.parse_int_query(q["attendees"], "attendees")
        v.check_interval(start, end)
        v.check_hours(start, end)  # generic 06:00-22:00 window, duration, granularity
        return {
            "date": date, "start": start, "end": end, "attendees": attendees,
            "rooms": store.available_rooms(date, start, end, attendees),
        }

    @api.get("/rooms/{room_id}/free-intervals")
    def free_intervals(room_id: str, request: Request):
        q = query(request, {"date"}, {"date"})
        date = v.parse_date(q["date"], "date")
        intervals = store.free_intervals(room_id, date)
        if intervals is None:
            raise errors.room_not_found()
        return {"room_id": room_id, "date": date, "intervals": intervals}

    @api.get("/reservations")
    def list_reservations(request: Request):
        q = query(request, {"date", "room_id"}, {"date"})
        date = v.parse_date(q["date"], "date")
        room_id = q.get("room_id")
        if room_id is not None and store.get_room(room_id) is None:
            raise errors.room_not_found("room_id")
        return {"reservations": store.list_reservations(date, room_id)}

    @api.get("/reservations/{reservation_id}")
    def get_reservation(reservation_id: str, request: Request):
        query(request, set(), set())
        res = store.get_reservation(reservation_id)
        if res is None:
            raise errors.reservation_not_found()
        return res

    @api.post("/reservations", status_code=201)
    async def create_reservation(request: Request):
        fields = {"room_id", "date", "start", "end", "title", "attendees"}
        body = v.check_body(await read_json(request), fields, fields)
        room_id = body["room_id"]
        if not isinstance(room_id, str) or not room_id:
            raise errors.invalid("Room id must be a non-empty string.", "room_id")
        data = {
            "room_id": room_id,
            "date": v.parse_date(body["date"], "date"),
            "start": v.parse_time(body["start"], "start"),
            "end": v.parse_time(body["end"], "end"),
            "title": v.parse_text(body["title"], "title", 120),
            "attendees": v.parse_int_body(body["attendees"], "attendees", 1),
        }
        v.check_interval(data["start"], data["end"])
        return store.create_reservation(data)

    @api.post("/reservations/{reservation_id}/cancel")
    async def cancel_reservation(reservation_id: str, request: Request):
        body = await read_json(request, allow_empty=True)
        v.check_body(body, set(), set())
        v.query_params(request.query_params.multi_items(), set(), set())
        res = store.cancel_reservation(reservation_id)
        if res is None:
            raise errors.reservation_not_found()
        return res

    @api.patch("/reservations/{reservation_id}")
    async def reschedule_reservation(reservation_id: str, request: Request):
        fields = {"room_id", "date", "start", "end", "attendees"}
        body = v.check_body(await read_json(request), fields, set())
        v.query_params(request.query_params.multi_items(), set(), set())
        if not body:
            raise errors.invalid("Provide at least one of room_id, date, start, end or attendees.", None)
        changes: dict = {}
        if "room_id" in body:
            if not isinstance(body["room_id"], str) or not body["room_id"]:
                raise errors.invalid("Room id must be a non-empty string.", "room_id")
            changes["room_id"] = body["room_id"]
        if "date" in body:
            changes["date"] = v.parse_date(body["date"], "date")
        if "start" in body:
            changes["start"] = v.parse_time(body["start"], "start")
        if "end" in body:
            changes["end"] = v.parse_time(body["end"], "end")
        if "attendees" in body:
            changes["attendees"] = v.parse_int_body(body["attendees"], "attendees", 1)
        if "start" in changes and "end" in changes:
            v.check_interval(changes["start"], changes["end"])
        return store.reschedule_reservation(reservation_id, changes)

    @api.get("/rooms/{room_id}/schedule")
    def get_schedule(room_id: str, request: Request):
        query(request, set(), set())
        out = store.get_schedule(room_id)
        if out is None:
            raise errors.room_not_found()
        return out

    @api.put("/rooms/{room_id}/schedule")
    async def put_schedule(room_id: str, request: Request):
        body = v.check_body(await read_json(request), {"weekly"}, {"weekly"})
        query(request, set(), set())
        weekly = v.parse_weekly(body["weekly"])
        return store.put_schedule(room_id, weekly)

    @api.get("/rooms/{room_id}/exceptions")
    def list_exceptions(room_id: str, request: Request):
        query(request, set(), set())
        out = store.list_exceptions(room_id)
        if out is None:
            raise errors.room_not_found()
        return out

    @api.put("/rooms/{room_id}/exceptions/{date}")
    async def put_exception(room_id: str, date: str, request: Request):
        date = v.parse_date(date, "date")
        body = v.check_body(await read_json(request), {"intervals"}, {"intervals"})
        query(request, set(), set())
        intervals = v.parse_intervals(body["intervals"], "intervals")
        return store.put_exception(room_id, date, intervals)

    @api.delete("/rooms/{room_id}/exceptions/{date}", status_code=204)
    def delete_exception(room_id: str, date: str, request: Request):
        date = v.parse_date(date, "date")
        query(request, set(), set())
        store.delete_exception(room_id, date)
        return Response(status_code=204)

    @api.api_route("/{rest:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"], include_in_schema=False)
    def unknown(rest: str):
        raise ApiError(404, "not_found", "No such API endpoint.", None)

    return api


def create_app(data_dir: str | Path | None = None, seed_path: Path | None = None,
               static_dir: Path | None = None) -> FastAPI:
    data_dir = Path(data_dir or os.environ.get("DATA_DIR") or "./data")
    store = Store(data_dir, seed_path or DEFAULT_SEED)
    app = FastAPI(title="Meeting-room reservations", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.store = store

    @app.exception_handler(ApiError)
    async def api_error(_: Request, exc: ApiError):
        return JSONResponse(exc.body(), status_code=exc.status)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(_: Request, exc: StarletteHTTPException):
        code = "method_not_allowed" if exc.status_code == 405 else "not_found"
        msg = "Method not allowed." if exc.status_code == 405 else "Resource not found."
        return JSONResponse({"error": {"code": code, "message": msg, "field": None}},
                            status_code=exc.status_code, headers=getattr(exc, "headers", None))

    @app.exception_handler(Exception)
    async def unexpected(_: Request, exc: Exception):
        return JSONResponse(
            {"error": {"code": "internal_error", "message": "Unexpected server error.", "field": None}},
            status_code=500,
        )

    app.include_router(build_router(store))
    static = Path(static_dir or DEFAULT_STATIC)
    if static.is_dir():
        app.mount("/", StaticFiles(directory=static, html=True), name="ui")
    return app
