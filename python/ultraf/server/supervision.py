"""Supervise and restart a worker callable."""
import asyncio
import inspect


class Supervisor:
    def __init__(self, target, restart: bool = True, delay: float = 1) -> None:
        self.target = target
        self.restart = restart
        self.delay = delay
        self.task: asyncio.Task | None = None

    async def run(self) -> None:
        self.task = asyncio.current_task()
        while True:
            try:
                result = self.target()
                if inspect.isawaitable(result):
                    await result
                if not self.restart:
                    return
            except asyncio.CancelledError:
                raise
            except Exception:
                if not self.restart:
                    raise
            # Pause before a restart so a fast-returning target does not
            # spin the loop without any backoff.
            await asyncio.sleep(self.delay)

    async def stop(self) -> None:
        if self.task is not None and not self.task.done():
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)
        self.task = None
