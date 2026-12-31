"""Background worker loop."""
import asyncio
from .queue import Queue

class Worker:
    def __init__(self, queue: Queue, handler, concurrency: int = 1) -> None:
        self.queue = queue
        self.handler = handler
        self.concurrency = concurrency
        self._tasks: list[asyncio.Task] = []

    async def run(self) -> None:
        async def consume():
            while True:
                item = await self.queue.get()
                try:
                    result = self.handler(item)
                    if hasattr(result, "__await__"):
                        await result
                finally:
                    await self.queue.task_done()
        self._tasks = [asyncio.create_task(consume()) for _ in range(self.concurrency)]
        await asyncio.gather(*self._tasks)

    async def stop(self) -> None:
        for task in self._tasks:
            task.cancel()
        await asyncio.gather(*self._tasks, return_exceptions=True)
