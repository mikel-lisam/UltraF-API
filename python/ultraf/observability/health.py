"""Health check registry."""
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone

@dataclass
class HealthStatus:
    status: str = "ok"
    checks: dict | None = None
    timestamp: datetime | None = None

class HealthRegistry:
    def __init__(self) -> None:
        self.checks: dict[str, Callable] = {}

    def register(self, name: str, check):
        self.checks[name] = check
        return check

    async def run(self) -> dict:
        import inspect
        results = {}
        for name, check in self.checks.items():
            try:
                value = check()
                if inspect.isawaitable(value):
                    value = await value
                results[name] = value if value is not None else "ok"
            except Exception as exc:
                results[name] = f"error: {exc}"
        return {"status": "ok" if all(value == "ok" or value is True for value in results.values()) else "degraded",
                "checks": results, "timestamp": datetime.now(timezone.utc).isoformat()}

health = HealthRegistry()
