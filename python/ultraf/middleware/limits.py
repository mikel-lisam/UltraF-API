"""Request-limit and rate-limit middleware.

These middleware make the security limits declared in configuration files
(``rate_limit_requests``, ``max_request_bytes``, ``max_header_bytes``)
actually enforced.  ``RequestLimitsMiddleware`` is always installed;
``RateLimitMiddleware`` is opt-in through configuration.
"""
from __future__ import annotations

from ultraf.exceptions import HTTPException
from ultraf.security.rate_limiting import RateLimiter
from ultraf.security.request_limits import RequestLimits

from .base import BaseMiddleware


class RequestLimitsMiddleware(BaseMiddleware):
    """Enforce body and header size limits on every request."""

    def __init__(
        self,
        max_request_bytes: int = 10 * 1024 * 1024,
        max_header_bytes: int = 64 * 1024,
        app=None,
    ) -> None:
        super().__init__(app)
        self.limits = RequestLimits(
            max_body_bytes=max_request_bytes, max_header_bytes=max_header_bytes
        )

    async def __call__(self, request, call_next):
        self.limits.check_headers(request.headers)
        self.limits.check_body(getattr(request, "_body", b""))
        return await call_next(request)


class RateLimitMiddleware(BaseMiddleware):
    """Enforce a per-client fixed-window rate limit.

    The client key defaults to the request's client host, falling back to a
    single bucket for requests without client metadata (for example the
    in-process test client).
    """

    def __init__(
        self,
        requests: int = 100,
        window_seconds: int = 60,
        key_func=None,
        app=None,
    ) -> None:
        super().__init__(app)
        if requests < 1:
            raise ValueError("requests must be at least 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        self.limiter = RateLimiter(requests=requests, window_seconds=window_seconds)
        self.key_func = key_func

    def _key(self, request) -> str:
        if self.key_func is not None:
            return str(self.key_func(request))
        client = getattr(request, "client", None)
        if client:
            return str(client[0])
        return "unknown"

    async def __call__(self, request, call_next):
        if not self.limiter.allow(self._key(request)):
            raise HTTPException(
                429,
                "Rate limit exceeded",
                headers={"retry-after": str(self.limiter.window_seconds)},
            )
        return await call_next(request)


__all__ = ["RequestLimitsMiddleware", "RateLimitMiddleware"]
