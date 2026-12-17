"""API error type and the stable error codes."""

from __future__ import annotations


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, field: str | None = None) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.field = field

    def body(self) -> dict[str, dict[str, str | None]]:
        return {"error": {"code": self.code, "message": self.message, "field": self.field}}


def invalid(message: str, field: str | None) -> ApiError:
    return ApiError(422, "invalid_request", message, field)


def room_not_found(field: str | None = None) -> ApiError:
    return ApiError(404, "room_not_found", "The room does not exist.", field)


def reservation_not_found() -> ApiError:
    return ApiError(404, "reservation_not_found", "The reservation does not exist.", None)
