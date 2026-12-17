"""API error type and the stable error codes."""
from __future__ import annotations


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, field: str | None = None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.field = field

    def body(self) -> dict:
        return {"error": {"code": self.code, "message": self.message, "field": self.field}}


def invalid(message: str, field: str | None) -> ApiError:
    return ApiError(422, "invalid_request", message, field)


def outside_hours(message: str, field: str = "end") -> ApiError:
    return ApiError(422, "outside_opening_hours", message, field)


def capacity_exceeded() -> ApiError:
    return ApiError(422, "capacity_exceeded", "The number of attendees exceeds the room capacity.", "attendees")


def room_exists() -> ApiError:
    return ApiError(409, "room_exists", "A room with this id is already registered.", "id")


def conflict() -> ApiError:
    return ApiError(409, "reservation_conflict", "The room already has an active reservation overlapping this time.", None)


def room_not_found(field: str | None = None) -> ApiError:
    return ApiError(404, "room_not_found", "No room with this id exists.", field)


def reservation_not_found() -> ApiError:
    return ApiError(404, "reservation_not_found", "No reservation with this id exists.", None)


def opening_conflict() -> ApiError:
    return ApiError(409, "opening_conflict", "An active reservation would lie outside the new opening hours.", None)


def exception_not_found() -> ApiError:
    return ApiError(404, "exception_not_found", "No calendar exception exists for this date.", None)


def reservation_cancelled() -> ApiError:
    return ApiError(409, "reservation_cancelled", "A cancelled reservation cannot be rescheduled.", None)
