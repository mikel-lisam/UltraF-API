"""Health check registry with isolated, bounded checks."""
from __future__ import annotations

import asyncio
import inspect
import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class HealthStatus:
    status: str = "ok"
    checks: dict | None = None
    timestamp: datetime | None = None


def _is_healthy(value: Any) -> bool:
    if isinstance(value, HealthStatus):
        return value.status is not None and _is_healthy(value.status)
    if value is None or value is True:
        return True
    if isinstance(value, str):
        return value.lower() in {"ok", "healthy", "ready", "alive", "pass", "passed"}
    if isinstance(value, dict):
        if "status" in value:
            return value["status"] is not None and _is_healthy(value["status"])
        if "ok" in value:
            return value["ok"] is True or value["ok"] == "ok"
        # A mapping without an explicit health result is not evidence of
        # readiness (for example, {"error": "failed"}).
        return False
    return False


def _result_value(value: Any) -> Any:
    """Use a stable public value while retaining structured check details."""
    if isinstance(value, HealthStatus):
        return _result_value(value.status)
    if value is None:
        return "ok"
    if isinstance(value, bool):
        return "ok" if value else "error"
    if isinstance(value, str) and value.lower() in {"healthy", "ready", "alive", "pass", "passed"}:
        return "ok"
    if isinstance(value, str) and value.lower() in {"error", "unhealthy", "not_ready", "failed"}:
        return "error"
    return value


class HealthRegistry:
    def __init__(self, timeout: float = 5.0) -> None:
        if timeout <= 0:
            raise ValueError("health check timeout must be positive")
        self.checks: dict[str, Callable] = {}
        self.timeout = float(timeout)

    def register(self, name: str, check):
        if not name or not callable(check):
            raise ValueError("A health check requires a name and callable")
        self.checks[name] = check
        return check

    async def _run_one(self, name: str, check: Callable) -> tuple[str, Any]:
        try:
            # Sync checks commonly perform database or network I/O.  Keep them
            # off the event loop and bound asynchronous checks as well.
            if inspect.iscoroutinefunction(check):
                value = await asyncio.wait_for(check(), timeout=self.timeout)
            else:
                value = await asyncio.wait_for(
                    asyncio.to_thread(check), timeout=self.timeout
                )
                if inspect.isawaitable(value):
                    value = await asyncio.wait_for(value, timeout=self.timeout)
            return name, _result_value(value)
        except asyncio.TimeoutError:
            logger.warning("Health check %s timed out", name)
            return name, "error"
        except asyncio.CancelledError:
            raise
        except Exception:
            # Do not expose credentials, URLs, or internal exception details
            # through a public health endpoint.
            logger.exception("Health check %s failed", name)
            return name, "error"

    async def run(self) -> dict:
        if self.checks:
            values = await asyncio.gather(
                *(self._run_one(name, check) for name, check in self.checks.items())
            )
            results = dict(values)
        else:
            results = {}
        healthy = all(_is_healthy(value) for value in results.values())
        return {
            "status": "ok" if healthy else "degraded",
            "checks": results,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


health = HealthRegistry()

__all__ = ["HealthRegistry", "HealthStatus", "health"]
