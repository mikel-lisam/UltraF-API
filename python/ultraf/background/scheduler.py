"""Periodic background scheduler."""
import asyncio
import inspect

from .tasks import get_task_options


class Scheduler:
    def __init__(self) -> None:
        self._tasks: list[asyncio.Task] = []

    def every(self, seconds: float, function, *args, **kwargs):
        """Schedule ``function`` to run every ``seconds`` seconds.

        If ``function`` was decorated with :func:`~ultraf.background.task`,
        the stored options are merged with the explicit ``kwargs``. Metadata
        keys (such as ``name``) are consumed by the scheduler and are not
        forwarded to the function as call arguments.
        """
        task_options = get_task_options(function)
        merged = {**task_options, **kwargs}
        name = merged.pop("name", None) or getattr(function, "__name__", "task")
        # Remaining keys are treated as call arguments for the function.
        call_kwargs = dict(merged)

        async def run():
            while True:
                try:
                    result = function(*args, **call_kwargs)
                    if inspect.isawaitable(result):
                        await result
                except Exception:
                    # A periodic task must never die from a single failure.
                    import logging

                    logging.getLogger("ultraf.background.scheduler").exception(
                        "Scheduled task %s failed", name
                    )
                await asyncio.sleep(seconds)

        task = asyncio.create_task(run())
        self._tasks.append(task)
        return task

    async def close(self) -> None:
        for task in self._tasks:
            task.cancel()
        await asyncio.gather(*self._tasks, return_exceptions=True)
