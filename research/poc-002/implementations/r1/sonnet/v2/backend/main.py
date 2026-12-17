"""FastAPI application: JSON API under /api and the built UI at /."""

from __future__ import annotations

import json
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import validation as v
from .errors import ApiError, invalid
from .store import Store

ROOT = Path(__file__).resolve().parent.parent
SEED_FILE = ROOT / "fixtures" / "seed.json"
STATIC_DIR = ROOT / "frontend" / "dist"


def _error_response(error: ApiError) -> JSONResponse:
    return JSONResponse(error.body(), status_code=error.status)


def _reject_constant(name: str) -> Any:
    raise ValueError(name)


async def read_json_object(request: Request, allow_empty: bool = False) -> dict[str, Any]:
    raw = await request.body()
    if allow_empty and not raw.strip():
        return {}
    try:
        parsed = json.loads(raw.decode("utf-8"), parse_constant=_reject_constant)
    except (ValueError, RecursionError):
        raise invalid("The request body is not valid JSON.", None) from None
    if not isinstance(parsed, dict):
        raise invalid("The request body must be a JSON object.", None)
    return parsed


def create_app(data_dir: Path | None = None) -> FastAPI:
    directory = data_dir or Path(os.environ.get("DATA_DIR") or "./data")

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        store = Store(directory, SEED_FILE)
        app.state.store = store
        yield
        store.close()

    app = FastAPI(
        title="Meeting rooms", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None
    )

    def store_of(request: Request) -> Store:
        store: Store = request.app.state.store
        return store

    @app.exception_handler(ApiError)
    async def on_api_error(_: Request, exc: ApiError) -> JSONResponse:
        return _error_response(exc)

    @app.exception_handler(StarletteHTTPException)
    async def on_http_error(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        code = "method_not_allowed" if exc.status_code == 405 else "not_found"
        message = "Method not allowed." if exc.status_code == 405 else "Resource not found."
        return _error_response(ApiError(exc.status_code, code, message, None))

    @app.get("/api/rooms")
    def list_rooms(request: Request) -> dict[str, Any]:
        v.single_query(request.query_params.multi_items(), ())
        return {"rooms": store_of(request).list_rooms()}

    @app.post("/api/rooms", status_code=201)
    async def create_room(request: Request) -> dict[str, Any]:
        body = await read_json_object(request)
        room_id, name, capacity = v.parse_room(body)
        return store_of(request).create_room(room_id, name, capacity)

    @app.get("/api/rooms/{room_id}")
    def get_room(room_id: str, request: Request) -> dict[str, Any]:
        v.single_query(request.query_params.multi_items(), ())
        return store_of(request).get_room(room_id)

    @app.get("/api/availability")
    def availability(request: Request) -> dict[str, Any]:
        names = ("date", "start", "end", "attendees")
        q = v.single_query(request.query_params.multi_items(), names)
        date = v.parse_date(q["date"], "date")
        start, end = v.parse_interval(q["start"], q["end"])
        attendees = v.parse_query_attendees(q["attendees"])
        v.check_query_window(start, end)
        rooms = store_of(request).available_rooms(date, start, end, attendees)
        return {"date": date, "start": start, "end": end, "attendees": attendees, "rooms": rooms}

    @app.get("/api/rooms/{room_id}/free-intervals")
    def free_intervals(room_id: str, request: Request) -> dict[str, Any]:
        q = v.single_query(request.query_params.multi_items(), ("date",))
        date = v.parse_date(q["date"], "date")
        store = store_of(request)
        store.get_room(room_id)
        return {
            "room_id": room_id,
            "date": date,
            "intervals": store.free_intervals(room_id, date),
        }

    @app.get("/api/reservations")
    def list_reservations(request: Request) -> dict[str, Any]:
        q = v.single_query(request.query_params.multi_items(), ("date",), ("room_id",))
        date = v.parse_date(q["date"], "date")
        room_id = q.get("room_id")
        return {"reservations": store_of(request).list_reservations(date, room_id)}

    @app.post("/api/reservations", status_code=201)
    async def create_reservation(request: Request) -> dict[str, Any]:
        body = await read_json_object(request)
        data = v.parse_reservation(body)
        store = store_of(request)
        return store.create_reservation(data)

    @app.get("/api/reservations/{reservation_id}")
    def get_reservation(reservation_id: str, request: Request) -> dict[str, Any]:
        v.single_query(request.query_params.multi_items(), ())
        return store_of(request).get_reservation(reservation_id)

    @app.post("/api/reservations/{reservation_id}/cancel")
    async def cancel_reservation(reservation_id: str, request: Request) -> dict[str, Any]:
        body = await read_json_object(request, allow_empty=True)
        v.single_query(request.query_params.multi_items(), ())
        if body:
            raise invalid("The request body must be empty.", next(iter(body)))
        return store_of(request).cancel_reservation(reservation_id)

    @app.patch("/api/reservations/{reservation_id}")
    async def reschedule_reservation(reservation_id: str, request: Request) -> dict[str, Any]:
        body = await read_json_object(request)
        v.single_query(request.query_params.multi_items(), ())
        changes = v.parse_reservation_patch(body)
        return store_of(request).reschedule_reservation(reservation_id, changes)

    @app.get("/api/rooms/{room_id}/schedule")
    def get_schedule(room_id: str, request: Request) -> dict[str, Any]:
        v.single_query(request.query_params.multi_items(), ())
        return store_of(request).get_schedule(room_id)

    @app.put("/api/rooms/{room_id}/schedule")
    async def put_schedule(room_id: str, request: Request) -> dict[str, Any]:
        body = await read_json_object(request)
        v.single_query(request.query_params.multi_items(), ())
        weekly = v.parse_schedule_body(body)
        return store_of(request).set_schedule(room_id, weekly)

    @app.get("/api/rooms/{room_id}/exceptions")
    def list_exceptions(room_id: str, request: Request) -> dict[str, Any]:
        v.single_query(request.query_params.multi_items(), ())
        return store_of(request).list_exceptions(room_id)

    @app.put("/api/rooms/{room_id}/exceptions/{date}")
    async def put_exception(room_id: str, date: str, request: Request) -> dict[str, Any]:
        body = await read_json_object(request)
        v.single_query(request.query_params.multi_items(), ())
        v.parse_date(date, "date")
        intervals = v.parse_exception_body(body)
        return store_of(request).set_exception(room_id, date, intervals)

    @app.delete("/api/rooms/{room_id}/exceptions/{date}", status_code=204)
    def delete_exception(room_id: str, date: str, request: Request) -> Response:
        v.single_query(request.query_params.multi_items(), ())
        v.parse_date(date, "date")
        store_of(request).delete_exception(room_id, date)
        return Response(status_code=204)

    @app.api_route("/api/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
    def unknown_api(path: str) -> Response:
        raise StarletteHTTPException(404)

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str) -> Response:
        root = STATIC_DIR.resolve()
        candidate = (root / path).resolve()
        if path and candidate.is_file() and candidate.is_relative_to(root):
            return FileResponse(candidate)
        index = root / "index.html"
        if "." in path.rsplit("/", 1)[-1] or not index.is_file():
            raise StarletteHTTPException(404)
        return FileResponse(index)

    return app
