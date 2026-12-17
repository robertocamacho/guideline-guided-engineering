"""Same-origin API and built React application."""

import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

from backend.schedules import ExceptionInput, ScheduleInput
from backend.storage import ROOT, Store
from backend.validation import (
    ApiError,
    BookingInput,
    DayInput,
    Input,
    ListInput,
    PatchInput,
    RoomInput,
    SearchInput,
    body,
    no_query,
    query,
    validate,
)


def create_app(data_dir: Path | None = None) -> FastAPI:
    app = FastAPI(title="Meeting rooms", docs_url=None, redoc_url=None, openapi_url=None)
    store = Store(data_dir if data_dir is not None else Path(os.getenv("DATA_DIR", "./data")))

    @app.exception_handler(ApiError)
    async def api_error(_request: Request, exc: ApiError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status,
            content={"error": {"code": exc.code, "message": exc.message, "field": exc.field}},
        )

    @app.exception_handler(HTTPException)
    async def http_error(_request: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {"code": "invalid_request", "message": f"{exc.detail}.", "field": None}
            },
        )

    @app.get("/api/rooms")
    def rooms(request: Request) -> dict[str, Any]:
        no_query(request)
        return {"rooms": store.rooms()}

    @app.post("/api/rooms", status_code=201)
    async def register_room(request: Request) -> dict[str, Any]:
        value = validate(RoomInput, await body(request))
        return store.add_room(value)

    @app.get("/api/rooms/{room_id}")
    def room(room_id: str, request: Request) -> dict[str, Any]:
        no_query(request)
        return store.get_room(room_id)

    @app.get("/api/rooms/{room_id}/schedule")
    def schedule(room_id: str, request: Request) -> dict[str, Any]:
        no_query(request)
        return store.get_schedule(room_id)

    @app.put("/api/rooms/{room_id}/schedule")
    async def save_schedule(room_id: str, request: Request) -> dict[str, Any]:
        value = validate(ScheduleInput, await body(request, nested_field="weekly"))
        return store.set_schedule(room_id, value.weekly)

    @app.get("/api/rooms/{room_id}/exceptions")
    def exceptions(room_id: str, request: Request) -> dict[str, Any]:
        no_query(request)
        return store.get_exceptions(room_id)

    @app.put("/api/rooms/{room_id}/exceptions/{day}")
    async def save_exception(room_id: str, day: str, request: Request) -> dict[str, Any]:
        validate(DayInput, {"date": day})
        value = validate(ExceptionInput, await body(request, nested_field="intervals"))
        return store.set_exception(room_id, day, value.intervals)

    @app.delete("/api/rooms/{room_id}/exceptions/{day}", status_code=204)
    def delete_exception(room_id: str, day: str, request: Request) -> Response:
        no_query(request)
        validate(DayInput, {"date": day})
        store.delete_exception(room_id, day)
        return Response(status_code=204)

    @app.get("/api/availability")
    def availability(request: Request) -> dict[str, Any]:
        value = query(request, SearchInput)
        value.check_hours()
        return {**value.model_dump(), "rooms": store.available(value)}

    @app.get("/api/rooms/{room_id}/free-intervals")
    def free_intervals(room_id: str, request: Request) -> dict[str, Any]:
        value = query(request, DayInput)
        return {
            "room_id": room_id,
            "date": value.date,
            "intervals": store.free_intervals(room_id, value.date),
        }

    @app.get("/api/reservations")
    def reservations(request: Request) -> dict[str, Any]:
        value = query(request, ListInput)
        return {"reservations": store.reservations(value.date, value.room_id)}

    @app.post("/api/reservations", status_code=201)
    async def book(request: Request) -> dict[str, Any]:
        value = validate(BookingInput, await body(request))
        value.check_hours()
        return store.book(value)

    @app.get("/api/reservations/{reservation_id}")
    def reservation(reservation_id: str, request: Request) -> dict[str, Any]:
        no_query(request)
        return store.get_reservation(reservation_id)

    @app.patch("/api/reservations/{reservation_id}")
    async def reschedule(reservation_id: str, request: Request) -> dict[str, Any]:
        value = validate(PatchInput, await body(request))
        return store.reschedule(reservation_id, value)

    @app.post("/api/reservations/{reservation_id}/cancel")
    async def cancel(reservation_id: str, request: Request) -> dict[str, Any]:
        validate(Input, await body(request, optional=True))
        return store.cancel(reservation_id)

    dist = ROOT / "frontend" / "dist"
    if (dist / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(dist / "index.html")

    return app
