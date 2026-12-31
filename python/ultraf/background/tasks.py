"""Background task collection."""
import inspect
from collections.abc import Callable


class BackgroundTasks:
    def __init__(self) -> None:
        self.tasks: list[tuple[Callable, tuple, dict]] = []

    def add_task(self, function, *args, **kwargs):
        self.tasks.append((function, args, kwargs))
        return function

    async def run(self) -> None:
        for function, args, kwargs in self.tasks:
            result = function(*args, **kwargs)
            if inspect.isawaitable(result):
                await result

def task(function=None, **kwargs):
    def decorator(func):
        func.__ultraf_background_task__ = kwargs
        return func
    return decorator(function) if function else decorator
