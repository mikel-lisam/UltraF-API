import asyncio

from ultraf.observability import Metrics, health


def test_metrics():
    metrics = Metrics()
    metrics.increment("requests", labels={"method": "GET"})
    assert list(metrics.snapshot().values()) == [1]

def test_health_checks():
    registry = type(health)()
    registry.register("db", lambda: "ok")
    result = asyncio.run(registry.run())
    assert result["status"] == "ok"
