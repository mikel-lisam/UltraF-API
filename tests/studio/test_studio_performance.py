"""Tests for the Studio Performance Lab backend (spec §21)."""
import asyncio
import time

import pytest

from ultraf.application import Application
from ultraf.studio.application import create_studio_app
from ultraf.studio.config import StudioConfig
from ultraf.studio.execution.native import NativeExecutor
from ultraf.studio.performance import PerformanceRunner, PerformanceResult
from ultraf.studio.storage.backups import StudioBackups


def _build_app():
    app = Application()
    app.get("/api/hello", lambda request: __import__("ultraf").responses.JSONResponse({"message": "hello"}))
    return app


def _executor():
    target = _build_app()
    return NativeExecutor(target)


def test_performance_result_serialisation():
    result = PerformanceResult(method="GET", url="/api/hello", total_requests=10, passed=10)
    payload = result.to_dict()
    assert payload["method"] == "GET"
    assert payload["total"] == 10
    assert payload["passed"] == 10
    assert "p95" in payload
    assert "throughput" in payload


def test_performance_runner_collects_metrics():
    async def scenario():
        runner = PerformanceRunner(_executor())
        result = await runner.run(
            {"method": "GET", "url": "/api/hello"},
            virtual_users=3,
            duration=0.2,
        )
        return result

    result = asyncio.run(scenario())
    assert result.total_requests > 0
    assert result.passed == result.total_requests
    assert result.failed == 0
    assert result.error_rate == 0.0
    assert result.p50 >= 0
    assert result.p95 >= result.p50
    assert result.p99 >= result.p95
    assert result.throughput > 0
    assert result.min_ms <= result.max_ms


def test_performance_runner_virtual_users_clamped():
    async def scenario():
        runner = PerformanceRunner(_executor())
        result = await runner.run(
            {"method": "GET", "url": "/api/hello"},
            virtual_users=9999,
            duration=0.1,
        )
        return result

    result = asyncio.run(scenario())
    assert result.total_requests > 0


def test_performance_route_endpoint():
    target = _build_app()
    studio = create_studio_app(target_app=target, config=StudioConfig(authentication_required=False))

    async def scenario():
        req = __import__("ultraf").requests.Request(
            "POST", "/studio/performance",
            headers={"content-type": "application/json"},
            body=b'{"request":{"method":"GET","url":"/api/hello"},"virtual_users":2,"duration":0.2}',
        )
        response = await studio.handle(req)
        return response

    response = asyncio.run(scenario())
    assert response.status_code == 200
    import json
    payload = json.loads(response.body)
    assert payload["total"] > 0
    assert "p95" in payload
