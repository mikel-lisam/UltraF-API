"""In-memory metrics registry."""
from collections import defaultdict
from threading import Lock


class Metrics:
    def __init__(self) -> None:
        self._values: defaultdict[tuple[object, ...], float] = defaultdict(float)
        self._lock = Lock()

    def increment(self, name: str, value: float = 1, labels: dict | None = None) -> None:
        key = (name, tuple(sorted((labels or {}).items())))
        with self._lock:
            self._values[key] += value

    def gauge(self, name: str, value: float, labels: dict | None = None) -> None:
        key = (name, tuple(sorted((labels or {}).items())))
        with self._lock:
            self._values[key] = value

    def snapshot(self) -> dict:
        return {str(key): value for key, value in self._values.items()}

    def clear(self) -> None:
        with self._lock:
            self._values.clear()

metrics = Metrics()
