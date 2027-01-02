"""Performance Lab — load-test engine for Studio (spec §21).

Runs a configurable load test against an UltraF application using the native
executor, collecting latency percentiles, throughput, and error-rate metrics.
The engine is concurrency-limited and timeout-bounded so a pathological
target can never exhaust host resources.
"""
from __future__ import annotations

import asyncio
import statistics
import time
from dataclasses import dataclass, field
from typing import Any

from .execution.policy import ExecutionPolicy


@dataclass
class PerformanceResult:
    """Aggregated load-test metrics."""

    method: str = "GET"
    url: str = "/"
    total_requests: int = 0
    passed: int = 0
    failed: int = 0
    avg_ms: float = 0.0
    p50: float = 0.0
    p95: float = 0.0
    p99: float = 0.0
    min_ms: float = 0.0
    max_ms: float = 0.0
    throughput: float = 0.0
    error_rate: float = 0.0
    duration_ms: float = 0.0
    latencies_ms: list[float] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "method": self.method,
            "url": self.url,
            "total": self.total_requests,
            "passed": self.passed,
            "failed": self.failed,
            "avg_ms": round(self.avg_ms, 3),
            "p50": round(self.p50, 3),
            "p95": round(self.p95, 3),
            "p99": round(self.p99, 3),
            "min_ms": round(self.min_ms, 3),
            "max_ms": round(self.max_ms, 3),
            "throughput": round(self.throughput, 2),
            "error_rate": round(self.error_rate, 3),
            "duration_ms": round(self.duration_ms, 3),
        }


def _percentile(sorted_values: list[float], fraction: float) -> float:
    """Return the ``fraction`` percentile of an ascending-sorted list."""
    if not sorted_values:
        return 0.0
    if len(sorted_values) == 1:
        return sorted_values[0]
    rank = fraction * (len(sorted_values) - 1)
    lower = int(rank)
    upper = min(lower + 1, len(sorted_values) - 1)
    weight = rank - lower
    return sorted_values[lower] + (sorted_values[upper] - sorted_values[lower]) * weight


class PerformanceRunner:
    """Concurrent load-test runner built on the native executor."""

    def __init__(self, executor: Any, policy: ExecutionPolicy | None = None) -> None:
        self.executor = executor
        self.policy = policy or getattr(executor, "policy", ExecutionPolicy())

    async def run(
        self,
        request: dict,
        *,
        virtual_users: int = 10,
        duration: float = 5.0,
        warmup: float = 0.0,
    ) -> PerformanceResult:
        """Execute a load test.

        ``virtual_users`` concurrent workers each issue requests in a tight
        loop until ``duration`` seconds elapse (plus a small ``warmup``
        period whose samples are discarded from the aggregate).
        """
        virtual_users = max(1, min(int(virtual_users), 500))
        duration = max(0.1, min(float(duration), 600.0))

        request_payload = {
            "method": request.get("method", "GET"),
            "url": request.get("url", "/"),
            "headers": request.get("headers") or {},
            "query": request.get("query") or {},
            "body": request.get("body"),
        }

        result = PerformanceResult(
            method=request_payload["method"],
            url=request_payload["url"],
        )

        stop = asyncio.Event()
        counters = {"completed": 0, "passed": 0, "failed": 0}
        latencies: list[float] = []
        lock = asyncio.Lock()

        async def worker() -> None:
            while not stop.is_set():
                started = time.perf_counter()
                try:
                    outcome = await self.executor.execute(request_payload)
                    elapsed = (time.perf_counter() - started) * 1000
                    async with lock:
                        counters["completed"] += 1
                        if outcome.ok:
                            counters["passed"] += 1
                        else:
                            counters["failed"] += 1
                        latencies.append(elapsed)
                except Exception:
                    elapsed = (time.perf_counter() - started) * 1000
                    async with lock:
                        counters["completed"] += 1
                        counters["failed"] += 1
                        latencies.append(elapsed)
                # Yield to let other workers run; avoids one worker starving
                # the rest under the event loop.
                await asyncio.sleep(0)

        workers = [asyncio.create_task(worker()) for _ in range(virtual_users)]
        total_start = time.perf_counter()
        try:
            if warmup > 0:
                await asyncio.sleep(min(float(warmup), 600.0))
                # Warmup samples are discarded from every aggregate.
                async with lock:
                    counters["completed"] = 0
                    counters["passed"] = 0
                    counters["failed"] = 0
                    latencies.clear()
                total_start = time.perf_counter()
            await asyncio.sleep(duration)
        finally:
            stop.set()
            await asyncio.gather(*workers, return_exceptions=True)
            result.duration_ms = (time.perf_counter() - total_start) * 1000

        result.total_requests = counters["completed"]
        result.passed = counters["passed"]
        result.failed = counters["failed"]
        result.error_rate = (result.failed / result.total_requests * 100) if result.total_requests else 0.0
        result.throughput = (
            result.total_requests / (result.duration_ms / 1000.0) if result.duration_ms else 0.0
        )
        if latencies:
            ordered = sorted(latencies)
            result.min_ms = ordered[0]
            result.max_ms = ordered[-1]
            result.avg_ms = statistics.fmean(ordered)
            result.p50 = _percentile(ordered, 0.50)
            result.p95 = _percentile(ordered, 0.95)
            result.p99 = _percentile(ordered, 0.99)
            result.latencies_ms = ordered
        return result


__all__ = ["PerformanceRunner", "PerformanceResult"]
