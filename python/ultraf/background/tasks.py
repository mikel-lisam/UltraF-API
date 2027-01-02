"""Background task collection.

Tasks added to a :class:`BackgroundTasks` collection are executed after the
response has been sent when the collection is attached to a
:class:`~ultraf.responses.Response` via its ``background`` parameter. Each
task is isolated: a failure in one task is logged but never aborts the
remaining tasks or the response.
"""
import inspect
import logging
from collections.abc import Callable, Coroutine
from typing import Any

logger = logging.getLogger("ultraf.background")


class BackgroundTasks:
    def __init__(self) -> None:
        self.tasks: list[tuple[Callable, tuple, dict]] = []

    def add_task(self, function, *args, **kwargs):
        self.tasks.append((function, args, kwargs))
        return function

    async def run(self) -> None:
        """Execute every task, isolating failures.

        A task that raises is logged and the remaining tasks still run, so
        one failing task can never turn a successful response into a 500.
        """
        for function, args, kwargs in self.tasks:
            try:
                result = function(*args, **kwargs)
                if inspect.isawaitable(result):
                    await result
            except Exception:
                logger.exception(
                    "Background task %s failed", getattr(function, "__name__", function)
                )

    def __call__(self) -> Coroutine[Any, Any, None]:
        # Allow ``Response(background=BackgroundTasks(...))``; the response
        # calls this with no arguments and gets back a coroutine to await.
        return self.run()


def task(function=None, **kwargs):
    """Mark a function as a background task.

    The metadata is available via :func:`get_task_options` and is consumed
    by :class:`~ultraf.background.scheduler.Scheduler` when registering
    periodic jobs.
    """
    def decorator(func):
        func.__ultraf_background_task__ = kwargs
        return func

    return decorator(function) if function else decorator


def get_task_options(func) -> dict:
    """Return the options stored by :func:`task`, or an empty dict."""
    return dict(getattr(func, "__ultraf_background_task__", {}))


__all__ = ["BackgroundTasks", "task", "get_task_options"]
