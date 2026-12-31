"""Middleware stack construction."""
import inspect

class MiddlewareManager:
    def __init__(self) -> None:
        self._middlewares: list[tuple[object, tuple, dict]] = []

    def add(self, middleware, *args, **kwargs):
        self._middlewares.append((middleware, args, kwargs))
        return middleware

    def wrap(self, endpoint):
        handler = endpoint
        for middleware, args, kwargs in reversed(self._middlewares):
            if inspect.isclass(middleware):
                try:
                    instance = middleware(*args, **kwargs)
                except TypeError:
                    instance = middleware(handler)
            else:
                instance = middleware
            previous = handler
            async def wrapped(request, _instance=instance, _next=previous):
                return await _instance(request, _next)
            handler = wrapped
        return handler

    def clear(self) -> None:
        self._middlewares.clear()

    def __iter__(self):
        return iter(item[0] for item in self._middlewares)
