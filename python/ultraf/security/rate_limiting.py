"""Thread-safe in-memory fixed-window rate limiter."""
from __future__ import annotations

import threading
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, requests: int = 100, window_seconds: int = 60, clock=time.monotonic) -> None:
        if requests < 1:
            raise ValueError("requests must be at least 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        self.requests = requests
        self.window_seconds = window_seconds
        self.clock = clock
        self._windows: defaultdict[tuple[str, int], deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str, cost: int = 1) -> bool:
        if cost < 1:
            raise ValueError("cost must be at least 1")
        with self._lock:
            now = self.clock()
            window = int(now // self.window_seconds)
            # Remove expired windows so a long-running process does not retain
            # an unbounded number of per-client buckets.
            for stored_key in list(self._windows):
                if stored_key[1] < window:
                    del self._windows[stored_key]
            bucket = self._windows[(str(key), window)]
            while bucket and now - bucket[0] >= self.window_seconds:
                bucket.popleft()
            if len(bucket) + cost > self.requests:
                return False
            bucket.extend([now] * cost)
            return True

    def reset(self, key: str | None = None) -> None:
        with self._lock:
            if key is None:
                self._windows.clear()
            else:
                for stored_key in list(self._windows):
                    if stored_key[0] == str(key):
                        del self._windows[stored_key]


__all__ = ["RateLimiter"]
