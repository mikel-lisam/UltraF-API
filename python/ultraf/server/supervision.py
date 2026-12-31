"""Supervise and restart a worker callable."""
import asyncio
import inspect

class Supervisor:
    def __init__(self, target, restart: bool = True, delay: float = 1) -> None:
        self.target = target
        self.restart = restart
        self.delay = delay
        self.task = None

    async def run(self) -> None:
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
            await asyncio.sleep(self.delay)

    async def stop(self) -> None:
        if self.task:
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)
