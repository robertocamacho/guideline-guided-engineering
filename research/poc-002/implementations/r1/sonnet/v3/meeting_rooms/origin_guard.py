"""Rejects state-changing browser requests that come from a foreign origin.

Cancellation accepts an empty body, so it is a CORS "simple request" that a foreign page could send
without a preflight. Browsers always attach `Origin` (and `Sec-Fetch-Site`) to such requests, so a
request whose `Origin` host differs from the `Host` it was sent to, or that declares
`Sec-Fetch-Site: cross-site`, is refused. Requests without these headers (scripts, curl, tests)
are accepted.
"""

from urllib.parse import urlsplit

from starlette.datastructures import Headers
from starlette.types import ASGIApp, Receive, Scope, Send

from meeting_rooms.errors import AppError, ErrorCode
from meeting_rooms.http_errors import error_response

_SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def is_foreign(headers: Headers) -> bool:
    """Report whether a browser declared a different origin than the one it is calling."""
    if headers.get("sec-fetch-site") == "cross-site":
        return True
    origin = headers.get("origin")
    if origin is None:
        return False
    return urlsplit(origin).netloc.lower() != headers.get("host", "").lower()


class OriginGuardMiddleware:
    """ASGI middleware refusing state-changing requests from a foreign origin."""

    def __init__(self, app: ASGIApp) -> None:
        self._app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if (
            scope["type"] == "http"
            and scope["method"] not in _SAFE_METHODS
            and is_foreign(Headers(scope=scope))
        ):
            response = error_response(
                AppError(ErrorCode.FOREIGN_ORIGIN, "Cross-origin requests are not allowed.")
            )
            await response(scope, receive, send)
            return
        await self._app(scope, receive, send)
