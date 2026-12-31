from .base import BaseMiddleware


class SecurityHeadersMiddleware(BaseMiddleware):
    async def __call__(self, request, call_next):
        response = await call_next(request)
        response.headers.setdefault("x-content-type-options", "nosniff")
        response.headers.setdefault("x-frame-options", "DENY")
        response.headers.setdefault("referrer-policy", "no-referrer")
        response.headers.setdefault("content-security-policy", "default-src 'self'")
        return response
