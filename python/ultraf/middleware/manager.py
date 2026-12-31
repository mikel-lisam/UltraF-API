"""Deterministic middleware stack construction and decorator support."""
from __future__ import annotations

import inspect


async def _call(handler, *args):
    result = handler(*args)
    if inspect.isawaitable(result):
        return await result
    return result


class MiddlewareManager:
    def __init__(self) -> None:
        self._middlewares: list[tuple[object, tuple, dict]] = []

    def add(self, middleware, *args, **kwargs):
        self._middlewares.append((middleware, args, kwargs))
        return middleware

    def __call__(self, function=None, **kwargs):
        """Allow ``@app.middleware`` and ``@app.middleware()``."""
        def decorator(endpoint):
            self.add(endpoint, **kwargs)
            return endpoint

        return decorator(function) if function is not None else decorator

    def wrap(self, endpoint):
        return self.wrap_with(endpoint, self._middlewares)

    @staticmethod
    def wrap_with(endpoint, middlewares):
        handler = endpoint
        for middleware, args, kwargs in reversed(middlewares):
            if inspect.isclass(middleware):
                try:
                    instance = middleware(*args, **kwargs)
                except TypeError:
                    instance = middleware(handler)
            elif args or kwargs:
                instance = middleware(*args, **kwargs)
            else:
                instance = middleware
            previous = handler

            async def wrapped(request, _instance=instance, _next=previous):
                return await _call(_instance, request, _next)

            handler = wrapped
        return handler

    def clear(self) -> None:
        self._middlewares.clear()

    def __iter__(self):
        return iter(item[0] for item in self._middlewares)


__all__ = ["MiddlewareManager"]
