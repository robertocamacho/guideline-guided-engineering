"""Controlled error vocabulary shared by every layer.

Every rejected request is reported with one stable `ErrorCode`, an English message for people and
the name of the offending field (or `None` when no single field applies).
"""

from enum import StrEnum


class ErrorCode(StrEnum):
    """Stable machine-readable error identifiers; clients must not depend on messages."""

    INVALID_REQUEST = "invalid_request"
    OUTSIDE_OPENING_HOURS = "outside_opening_hours"
    CAPACITY_EXCEEDED = "capacity_exceeded"
    ROOM_EXISTS = "room_exists"
    RESERVATION_CONFLICT = "reservation_conflict"
    RESERVATION_CANCELLED = "reservation_cancelled"
    OPENING_CONFLICT = "opening_conflict"
    EXCEPTION_NOT_FOUND = "exception_not_found"
    ROOM_NOT_FOUND = "room_not_found"
    RESERVATION_NOT_FOUND = "reservation_not_found"
    FOREIGN_ORIGIN = "foreign_origin"
    NOT_FOUND = "not_found"
    METHOD_NOT_ALLOWED = "method_not_allowed"
    INTERNAL_ERROR = "internal_error"


class AppError(Exception):
    """A request that is rejected for a known reason. A rejected request changes nothing."""

    def __init__(self, code: ErrorCode, message: str, field: str | None = None) -> None:
        """Create an error; `field` names the offending input, or None when none applies."""
        super().__init__(message)
        self.code = code
        self.message = message
        self.field = field
