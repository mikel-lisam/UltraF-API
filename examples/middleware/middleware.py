import time

from ultraf.middleware import BaseMiddleware


class RequestTimer(BaseMiddleware):
    async def __call__(self, request, call_next):
        started = time.perf_counter()
        response = await call_next(request)
        response.headers["x-example-time"] = str(time.perf_counter() - started)
        return response
