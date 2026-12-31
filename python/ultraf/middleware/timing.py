import time

from .base import BaseMiddleware


class TimingMiddleware(BaseMiddleware):
    async def __call__(self, request, call_next):
        started = time.perf_counter()
        response = await call_next(request)
        response.headers["x-process-time"] = str(time.perf_counter() - started)
        return response
