"""Asyncio queue abstraction."""
import asyncio


class Queue:
    def __init__(self, maxsize: int = 0) -> None:
        self._queue: asyncio.Queue[object] = asyncio.Queue(maxsize=maxsize)

    async def put(self, item) -> None:
        await self._queue.put(item)

    async def get(self):
        return await self._queue.get()

    async def task_done(self) -> None:
        self._queue.task_done()

    def qsize(self) -> int:
        return self._queue.qsize()

    def empty(self) -> bool:
        return self._queue.empty()

    async def join(self) -> None:
        """Wait until all queued items have been marked as done."""
        await self._queue.join()


QueueClient = Queue

__all__ = ["Queue", "QueueClient"]
