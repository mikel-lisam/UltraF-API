"""Periodic background scheduler."""
import asyncio
import inspect


class Scheduler:
    def __init__(self) -> None:
        self._tasks: list[asyncio.Task] = []

    def every(self, seconds: float, function, *args, **kwargs):
        async def run():
            while True:
                result = function(*args, **kwargs)
                if inspect.isawaitable(result):
                    await result
                await asyncio.sleep(seconds)
        task = asyncio.create_task(run())
        self._tasks.append(task)
        return task

    async def close(self) -> None:
        for task in self._tasks:
            task.cancel()
        await asyncio.gather(*self._tasks, return_exceptions=True)
