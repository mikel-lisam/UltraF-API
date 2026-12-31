"""Lifespan hooks for application startup and shutdown."""
import inspect
from collections.abc import Callable
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app):
    yield {}

class Lifespan:
    def __init__(self, app) -> None:
        self.app = app
        self.startup_handlers: list[Callable] = []
        self.shutdown_handlers: list[Callable] = []

    def on_startup(self, handler: Callable):
        self.startup_handlers.append(handler)
        return handler

    def on_shutdown(self, handler: Callable):
        self.shutdown_handlers.append(handler)
        return handler

    async def _call(self, handler: Callable) -> None:
        try:
            takes_app = len(inspect.signature(handler).parameters) > 0
        except (TypeError, ValueError):
            takes_app = True
        result = handler(self.app) if takes_app else handler()
        if hasattr(result, "__await__"):
            await result

    async def startup(self) -> None:
        for handler in self.startup_handlers:
            await self._call(handler)

    async def shutdown(self) -> None:
        for handler in reversed(self.shutdown_handlers):
            await self._call(handler)
