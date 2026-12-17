"""JSON API under `/api`: routing and translation between HTTP and the use cases.

Handlers parse and validate input first (`parsing`), call one use case (`service`) and shape the
result with the exchange contract (`schemas`). Errors are raised as `AppError` and rendered by
`main`'s exception handlers.
"""

from fastapi import APIRouter, Request, Response
from starlette.concurrency import run_in_threadpool

from meeting_rooms import parsing
from meeting_rooms.schemas import (
    AvailabilityBody,
    ExceptionBody,
    ExceptionsBody,
    FreeIntervalsBody,
    ReservationBody,
    ReservationsBody,
    RoomBody,
    RoomsBody,
    ScheduleBody,
    availability_body,
    exception_body,
    exceptions_body,
    interval_body,
    reservation_body,
    room_body,
    schedule_body,
)
from meeting_rooms.service import ReservationService


def build_router(service: ReservationService) -> APIRouter:
    router = APIRouter(prefix="/api")

    @router.get("/rooms")
    def list_rooms() -> RoomsBody:
        return RoomsBody(rooms=[room_body(room) for room in service.list_rooms()])

    @router.get("/rooms/{room_id}")
    def get_room(room_id: str) -> RoomBody:
        return room_body(service.get_room(room_id))

    @router.post("/rooms", status_code=201)
    async def register_room(request: Request) -> RoomBody:
        room = parsing.parse_new_room(await request.body())
        return room_body(await run_in_threadpool(service.register_room, room))

    @router.get("/availability")
    def find_available_rooms(request: Request) -> AvailabilityBody:
        query = parsing.parse_availability_query(request.query_params.multi_items())
        return availability_body(query, service.find_available_rooms(query))

    @router.get("/rooms/{room_id}/free-intervals")
    def free_intervals(room_id: str, request: Request) -> FreeIntervalsBody:
        day = parsing.parse_day_query(request.query_params.multi_items())
        intervals = service.free_intervals(room_id, day)
        return FreeIntervalsBody(
            room_id=room_id,
            date=day.isoformat(),
            intervals=[interval_body(interval) for interval in intervals],
        )

    router.include_router(_build_reservation_router(service))
    router.include_router(_build_calendar_router(service))
    return router


def _build_reservation_router(service: ReservationService) -> APIRouter:
    """Listing, booking, rescheduling and cancelling reservations."""
    router = APIRouter()

    @router.get("/reservations")
    def list_reservations(request: Request) -> ReservationsBody:
        query = parsing.parse_reservations_query(request.query_params.multi_items())
        reservations = service.list_reservations(query.day, query.room_id)
        return ReservationsBody(reservations=[reservation_body(r) for r in reservations])

    @router.get("/reservations/{reservation_id}")
    def get_reservation(reservation_id: str) -> ReservationBody:
        return reservation_body(service.get_reservation(reservation_id))

    @router.post("/reservations", status_code=201)
    async def book(request: Request) -> ReservationBody:
        command = parsing.parse_new_reservation(await request.body())
        return reservation_body(await run_in_threadpool(service.book, command))

    @router.patch("/reservations/{reservation_id}")
    async def reschedule(reservation_id: str, request: Request) -> ReservationBody:
        changes = parsing.parse_reservation_changes(await request.body())
        return reservation_body(
            await run_in_threadpool(service.reschedule, reservation_id, changes)
        )

    @router.post("/reservations/{reservation_id}/cancel")
    async def cancel(reservation_id: str, request: Request) -> ReservationBody:
        parsing.check_cancel_body(await request.body())
        return reservation_body(await run_in_threadpool(service.cancel, reservation_id))

    return router


def _build_calendar_router(service: ReservationService) -> APIRouter:
    """Weekly schedules and calendar exceptions of a room."""
    router = APIRouter()

    @router.get("/rooms/{room_id}/schedule")
    def get_schedule(room_id: str) -> ScheduleBody:
        return schedule_body(room_id, service.get_calendar(room_id))

    @router.put("/rooms/{room_id}/schedule")
    async def put_schedule(room_id: str, request: Request) -> ScheduleBody:
        weekly = parsing.parse_weekly_schedule(await request.body())
        calendar = await run_in_threadpool(service.replace_schedule, room_id, weekly)
        return schedule_body(room_id, calendar)

    @router.get("/rooms/{room_id}/exceptions")
    def list_exceptions(room_id: str) -> ExceptionsBody:
        return exceptions_body(room_id, service.get_calendar(room_id))

    @router.put("/rooms/{room_id}/exceptions/{day}")
    async def put_exception(room_id: str, day: str, request: Request) -> ExceptionBody:
        parsed_day = parsing.parse_exception_date(day)
        opening = parsing.parse_exception_opening(await request.body())
        stored = await run_in_threadpool(service.set_exception, room_id, parsed_day, opening)
        return exception_body(parsed_day, stored)

    @router.delete("/rooms/{room_id}/exceptions/{day}", status_code=204)
    async def delete_exception(room_id: str, day: str) -> Response:
        await run_in_threadpool(
            service.delete_exception, room_id, parsing.parse_exception_date(day)
        )
        return Response(status_code=204)

    return router
