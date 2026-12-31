"""Dead-letter queue for failed jobs."""
from collections import deque


class DeadLetterQueue:
    def __init__(self, maxsize: int = 1000) -> None:
        self.items: deque[dict] = deque(maxlen=maxsize)

    def add(self, job, error: Exception | None = None) -> None:
        self.items.append({"job": job, "error": str(error) if error else None})

    def drain(self) -> list:
        items = list(self.items)
        self.items.clear()
        return items
