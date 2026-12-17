"""Controlled failures shared by validation, services and HTTP handling."""

from typing import Literal

ErrorCode = Literal[
    "invalid_request",
    "outside_opening_hours",
    "capacity_exceeded",
    "room_exists",
    "reservation_conflict",
    "room_not_found",
    "reservation_not_found",
    "exception_not_found",
    "opening_conflict",
    "reservation_cancelled",
    "origin_not_allowed",
    "http_error",
    "storage_unavailable",
    "internal_error",
]


class AppError(Exception):
    """A classified failure with a stable public code and optional field."""

    def __init__(
        self, status: int, code: ErrorCode, message: str, field: str | None = None
    ) -> None:
        """Capture the public failure without exposing internal exception details."""
        self.status = status
        self.code = code
        self.message = message
        self.field = field
        super().__init__(message)


def invalid(field: str | None, message: str = "Please provide a valid value.") -> AppError:
    """Create a request-boundary validation failure."""
    return AppError(422, "invalid_request", message, field)
