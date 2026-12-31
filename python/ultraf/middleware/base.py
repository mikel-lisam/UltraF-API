"""Asynchronous middleware interface."""
class BaseMiddleware:
    def __init__(self, app=None) -> None:
        self.app = app

    async def __call__(self, request, call_next):
        return await call_next(request)

Middleware = BaseMiddleware
