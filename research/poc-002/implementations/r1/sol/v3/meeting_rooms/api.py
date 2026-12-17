"""Same-origin HTTP application and static React build."""

import logging
import os
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import Response

from meeting_rooms.contracts import (
    Availability,
    AvailableRooms,
    CalendarException,
    DateQuery,
    EmptyBody,
    ExceptionBody,
    FreeIntervals,
    NewReservation,
    Reschedule,
    Reservation,
    ReservationQuery,
    Reservations,
    Room,
    RoomExceptions,
    Rooms,
    RoomSchedule,
    ScheduleBody,
)
from meeting_rooms.errors import AppError
from meeting_rooms.persistence import Store
from meeting_rooms.service import ReservationsService, require_reservation, require_room
from meeting_rooms.validation import body, query, validated

ROOT = Path(__file__).resolve().parent.parent


def error_response(error: AppError) -> JSONResponse:
    """Serialize only the public error fields."""
    return JSONResponse(
        status_code=error.status,
        content={
            "error": {
                "code": error.code,
                "message": error.message,
                "field": error.field,
            }
        },
    )


def create_app(data_dir: Path | None = None) -> FastAPI:
    """Initialize durable storage once, then expose the exact API and built UI."""
    store = Store(
        data_dir or Path(os.environ.get("DATA_DIR", "./data")), ROOT / "fixtures/seed.json"
    )
    service = ReservationsService(store)
    app = FastAPI(title="Meeting rooms", docs_url=None, redoc_url=None, openapi_url=None)

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, error: Exception) -> JSONResponse:
        logging.getLogger(__name__).error("Unhandled application failure", exc_info=error)
        return error_response(AppError(500, "internal_error", "An internal error occurred."))

    @app.exception_handler(AppError)
    async def controlled_error(request: Request, error: AppError) -> JSONResponse:
        return error_response(error)

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, error: HTTPException) -> JSONResponse:
        return error_response(AppError(error.status_code, "http_error", f"{error.detail}."))

    @app.middleware("http")
    async def same_origin(request: Request, call_next: RequestResponseEndpoint) -> Response:
        if request.method not in {"GET", "HEAD", "OPTIONS"}:
            origin = request.headers.get("origin")
            if (
                origin is not None and origin != str(request.base_url).rstrip("/")
            ) or request.headers.get("sec-fetch-site") == "cross-site":
                return error_response(
                    AppError(403, "origin_not_allowed", "Cross-origin changes are not allowed.")
                )
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.get("/api/rooms")
    def rooms(filters: EmptyBody = Depends(query(EmptyBody))) -> Rooms:
        with store.transaction() as session:
            return Rooms(rooms=session.rooms())

    @app.post("/api/rooms", status_code=201)
    def register_room(
        room: Room = Depends(body(Room)), filters: EmptyBody = Depends(query(EmptyBody))
    ) -> Room:
        return service.register_room(room)

    @app.get("/api/rooms/{room_id}")
    def room(room_id: str, filters: EmptyBody = Depends(query(EmptyBody))) -> Room:
        with store.transaction() as session:
            return require_room(session, room_id, None)

    @app.get("/api/availability")
    def availability(filters: Availability = Depends(query(Availability))) -> AvailableRooms:
        return service.availability(filters)

    @app.get("/api/rooms/{room_id}/free-intervals")
    def free(room_id: str, filters: DateQuery = Depends(query(DateQuery))) -> FreeIntervals:
        return service.free(room_id, filters.date)

    @app.get("/api/rooms/{room_id}/schedule")
    def schedule(room_id: str, filters: EmptyBody = Depends(query(EmptyBody))) -> RoomSchedule:
        return service.schedule(room_id)

    @app.put("/api/rooms/{room_id}/schedule")
    def save_schedule(
        room_id: str,
        payload: ScheduleBody = Depends(body(ScheduleBody)),
        filters: EmptyBody = Depends(query(EmptyBody)),
    ) -> RoomSchedule:
        return service.save_schedule(room_id, payload.weekly)

    @app.get("/api/rooms/{room_id}/exceptions")
    def exceptions(room_id: str, filters: EmptyBody = Depends(query(EmptyBody))) -> RoomExceptions:
        return service.exceptions(room_id)

    @app.put("/api/rooms/{room_id}/exceptions/{date}")
    def save_exception(
        room_id: str,
        date: str,
        payload: ExceptionBody = Depends(body(ExceptionBody)),
        filters: EmptyBody = Depends(query(EmptyBody)),
    ) -> CalendarException:
        checked = validated(DateQuery, {"date": date})
        return service.save_exception(
            room_id, CalendarException(date=checked.date, intervals=payload.intervals)
        )

    @app.delete("/api/rooms/{room_id}/exceptions/{date}", status_code=204)
    def delete_exception(
        room_id: str, date: str, filters: EmptyBody = Depends(query(EmptyBody))
    ) -> Response:
        checked = validated(DateQuery, {"date": date})
        service.delete_exception(room_id, checked.date)
        return Response(status_code=204)

    @app.get("/api/reservations")
    def reservations(filters: ReservationQuery = Depends(query(ReservationQuery))) -> Reservations:
        with store.transaction() as session:
            if filters.room_id is not None:
                require_room(session, filters.room_id, "room_id")
            return Reservations(reservations=session.reservations(filters.date, filters.room_id))

    @app.post("/api/reservations", status_code=201)
    def book(
        reservation: NewReservation = Depends(body(NewReservation)),
        filters: EmptyBody = Depends(query(EmptyBody)),
    ) -> Reservation:
        return service.book(reservation)

    @app.get("/api/reservations/{reservation_id}")
    def reservation(
        reservation_id: str, filters: EmptyBody = Depends(query(EmptyBody))
    ) -> Reservation:
        with store.transaction() as session:
            return require_reservation(session, reservation_id)

    @app.patch("/api/reservations/{reservation_id}")
    def reschedule(
        reservation_id: str,
        payload: Reschedule = Depends(body(Reschedule)),
        filters: EmptyBody = Depends(query(EmptyBody)),
    ) -> Reservation:
        return service.reschedule(reservation_id, payload)

    @app.post("/api/reservations/{reservation_id}/cancel")
    def cancel(
        reservation_id: str,
        payload: EmptyBody = Depends(body(EmptyBody, optional=True)),
        filters: EmptyBody = Depends(query(EmptyBody)),
    ) -> Reservation:
        return service.cancel(reservation_id)

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(ROOT / "frontend/dist/index.html")

    app.mount("/assets", StaticFiles(directory=ROOT / "frontend/dist/assets", check_dir=False))
    return app
