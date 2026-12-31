"""Background worker loops with failure isolation and clean cancellation."""
from __future__ import annotations

import asyncio
import inspect
import logging

from .queue import Queue

logger = logging.getLogger(__name__)


class Worker:
    def __init__(self, queue: Queue, handler, concurrency: int = 1) -> None:
        if concurrency < 1:
            raise ValueError("Worker concurrency must be at least 1")
        self.queue = queue
        self.handler = handler
        self.concurrency = concurrency
        self._tasks: list[asyncio.Task] = []
        self._stopping = False

    async def run(self) -> None:
        if self._tasks:
            raise RuntimeError("Worker is already running")
        self._stopping = False

        async def consume() -> None:
            while True:
                item = await self.queue.get()
                try:
                    result = self.handler(item)
                    if inspect.isawaitable(result):
                        await result
                except asyncio.CancelledError:
                    # Cancellation of an in-flight job must still mark the
                    # queue item as finished before the consumer exits.
                    raise
                except Exception:
                    # A bad job must not silently terminate the only consumer
                    # or prevent later jobs from being processed.
                    logger.exception("Background job failed")
                finally:
                    await self.queue.task_done()

        self._tasks = [
            asyncio.create_task(consume(), name=f"ultraf-worker-{index}")
            for index in range(self.concurrency)
        ]
        try:
            await asyncio.gather(*self._tasks)
        except asyncio.CancelledError:
            if not self._stopping:
                raise
        finally:
            # If a queue implementation fails, do not leave sibling consumers
            # running in the background.
            for task in self._tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*self._tasks, return_exceptions=True)

    async def stop(self) -> None:
        self._stopping = True
        tasks = list(self._tasks)
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        self._tasks.clear()


__all__ = ["Worker"]
