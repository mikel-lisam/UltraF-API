"""CORS middleware with explicit origin and credential safeguards."""
from ultraf.responses import Response

from .base import BaseMiddleware


class CORSMiddleware(BaseMiddleware):
    def __init__(self, allow_origins=None, allow_methods=None, allow_headers=None,
                 allow_credentials: bool = False, max_age: int = 600, app=None) -> None:
        super().__init__(app)
        if isinstance(allow_origins, str):
            allow_origins = [allow_origins]
        if isinstance(allow_methods, str):
            allow_methods = [allow_methods]
        if isinstance(allow_headers, str):
            allow_headers = [allow_headers]
        self.allow_origins = set(allow_origins or [])
        if allow_credentials and "*" in self.allow_origins:
            raise ValueError("CORS wildcard origins cannot be combined with credentials")
        self.allow_methods = allow_methods or ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
        self.allow_headers = allow_headers or ["content-type", "authorization"]
        self.allow_credentials = allow_credentials
        self.max_age = max_age

    async def __call__(self, request, call_next):
        if request.method == "OPTIONS" and request.headers.get("access-control-request-method"):
            response = Response(status_code=204)
        else:
            response = await call_next(request)
        origin = request.headers.get("origin")
        if origin and self.allow_origins and (origin in self.allow_origins or "*" in self.allow_origins):
            wildcard = "*" in self.allow_origins and origin not in self.allow_origins
            response.headers["access-control-allow-origin"] = "*" if wildcard else origin
            vary = response.headers.get("vary", "")
            if "origin" not in vary.lower():
                response.headers["vary"] = f"{vary}, Origin" if vary else "Origin"
            response.headers["access-control-allow-methods"] = ", ".join(self.allow_methods)
            response.headers["access-control-allow-headers"] = ", ".join(self.allow_headers)
            response.headers["access-control-max-age"] = str(self.max_age)
            if self.allow_credentials:
                response.headers["access-control-allow-credentials"] = "true"
        return response


__all__ = ["CORSMiddleware"]
