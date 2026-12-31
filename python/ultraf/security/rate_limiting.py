"""In-memory fixed-window rate limiter."""
import time
from collections import defaultdict

class RateLimiter:
    def __init__(self, requests: int = 100, window_seconds: int = 60, clock=time.monotonic) -> None:
        self.requests = requests
        self.window_seconds = window_seconds
        self.clock = clock
        self._windows: defaultdict[tuple[str, int], list[float]] = defaultdict(list)

    def allow(self, key: str, cost: int = 1) -> bool:
        now = self.clock()
        window = int(now // self.window_seconds)
        bucket = self._windows[(key, window)]
        bucket[:] = [timestamp for timestamp in bucket if now - timestamp < self.window_seconds]
        if len(bucket) + cost > self.requests:
            return False
        bucket.extend([now] * cost)
        return True

    def reset(self, key: str | None = None) -> None:
        if key is None:
            self._windows.clear()
        else:
            for stored_key in list(self._windows):
                if stored_key[0] == key:
                    del self._windows[stored_key]
