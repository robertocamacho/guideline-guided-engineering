"""Application assembly: configuration, error handlers, API router and the built browser UI."""

import logging
import os
from pathlib import Path
from typing import cast

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.staticfiles import StaticFiles

from meeting_rooms.api import build_router
from meeting_rooms.errors import AppError, ErrorCode
from meeting_rooms.http_errors import error_response
from meeting_rooms.origin_guard import OriginGuardMiddleware
from meeting_rooms.seed import open_database
from meeting_rooms.service import ReservationService

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SEED_FILE = PROJECT_ROOT / "fixtures" / "seed.json"
DEFAULT_STATIC_DIR = PROJECT_ROOT / "frontend" / "dist"

logger = logging.getLogger("meeting_rooms")


def _handle_app_error(_request: Request, error: Exception) -> JSONResponse:
    return error_response(cast(AppError, error))  # registered for AppError only


def _handle_http_error(_request: Request, error: Exception) -> JSONResponse:
    if cast(StarletteHTTPException, error).status_code == 405:  # registered for it only
        return error_response(AppError(ErrorCode.METHOD_NOT_ALLOWED, "Method not allowed."))
    return error_response(AppError(ErrorCode.NOT_FOUND, "Resource not found."))


def _handle_unexpected_error(_request: Request, error: Exception) -> JSONResponse:
    logger.error("Unhandled error", exc_info=error)
    return error_response(AppError(ErrorCode.INTERNAL_ERROR, "An unexpected error occurred."))


def create_app(
    data_dir: Path,
    static_dir: Path | None = DEFAULT_STATIC_DIR,
    seed_file: Path = DEFAULT_SEED_FILE,
) -> FastAPI:
    """Build the application; `data_dir` holds every piece of mutable data."""
    app = FastAPI(title="Meeting rooms", docs_url=None, redoc_url=None, openapi_url=None)
    app.add_exception_handler(AppError, _handle_app_error)
    app.add_exception_handler(StarletteHTTPException, _handle_http_error)
    app.add_exception_handler(Exception, _handle_unexpected_error)
    app.add_middleware(OriginGuardMiddleware)
    service = ReservationService(open_database(data_dir, seed_file))
    app.include_router(build_router(service))
    if static_dir is not None and static_dir.is_dir():
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="ui")
    else:
        logger.warning("Browser UI not built (%s); serving the API only.", static_dir)
    return app


def create_app_from_environment() -> FastAPI:
    """Uvicorn factory: `DATA_DIR` (default `./data`) selects where the database lives."""
    return create_app(Path(os.environ.get("DATA_DIR", "data")))
