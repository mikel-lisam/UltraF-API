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

    @property
    def middlewares(self) -> list[tuple[object, tuple, dict]]:
        """The registered middleware entries ``(middleware, args, kwargs)``."""
        return list(self._middlewares)

    def __call__(self, function=None, **kwargs):
        """Allow ``@app.middleware`` and ``@app.middleware()``."""
        def decorator(endpoint):
            self.add(endpoint, **kwargs)
            return endpoint

        return decorator(function) if function is not None else decorator

    def wrap(self, endpoint):
        return self.wrap_with(endpoint, self._middlewares)

    @staticmethod
    def _instantiate(middleware, args, kwargs, handler):
        """Instantiate a middleware entry without masking real TypeErrors.

        Handler-style classes (``class M: def __init__(self, handler)``) are
        constructed with the next handler.  Factory-style classes and
        instances are constructed with their declared arguments.  The choice
        is made from the signature instead of by catching ``TypeError`` from
        the constructor, which would also hide genuine construction errors.
        """
        if not inspect.isclass(middleware):
            if args or kwargs:
                return middleware(*args, **kwargs)
            return middleware
        try:
            signature = inspect.signature(middleware.__init__)
            positional = [
                parameter
                for parameter in signature.parameters.values()
                if parameter.kind
                in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
            ]
        except (TypeError, ValueError):
            positional = []
        handler_style = (
            not args
            and not kwargs
            and len(positional) == 2
            and positional[0].name == "self"
            and positional[1].default is inspect.Parameter.empty
        )
        if handler_style:
            return middleware(handler)
        if args or kwargs:
            return middleware(*args, **kwargs)
        return middleware()

    @staticmethod
    def wrap_with(endpoint, middlewares):
        handler = endpoint
        for middleware, args, kwargs in reversed(middlewares):
            instance = MiddlewareManager._instantiate(middleware, args, kwargs, handler)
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
