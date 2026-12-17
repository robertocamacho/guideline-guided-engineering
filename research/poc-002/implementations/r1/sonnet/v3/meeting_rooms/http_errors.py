"""Mapping of controlled errors to HTTP responses (one error shape for every layer)."""

from fastapi.responses import JSONResponse

from meeting_rooms.errors import AppError, ErrorCode
from meeting_rooms.schemas import ErrorBody, ErrorDetail

STATUS_BY_CODE: dict[ErrorCode, int] = {
    ErrorCode.INVALID_REQUEST: 422,
    ErrorCode.OUTSIDE_OPENING_HOURS: 422,
    ErrorCode.CAPACITY_EXCEEDED: 422,
    ErrorCode.ROOM_EXISTS: 409,
    ErrorCode.RESERVATION_CONFLICT: 409,
    ErrorCode.RESERVATION_CANCELLED: 409,
    ErrorCode.OPENING_CONFLICT: 409,
    ErrorCode.EXCEPTION_NOT_FOUND: 404,
    ErrorCode.ROOM_NOT_FOUND: 404,
    ErrorCode.RESERVATION_NOT_FOUND: 404,
    ErrorCode.FOREIGN_ORIGIN: 403,
    ErrorCode.NOT_FOUND: 404,
    ErrorCode.METHOD_NOT_ALLOWED: 405,
    ErrorCode.INTERNAL_ERROR: 500,
}


def error_response(error: AppError) -> JSONResponse:
    body = ErrorBody(
        error=ErrorDetail(code=error.code.value, message=error.message, field=error.field)
    )
    return JSONResponse(body.model_dump(), status_code=STATUS_BY_CODE[error.code])
