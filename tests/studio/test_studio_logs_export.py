"""Tests for the Studio logs export feature."""
import asyncio
import json

from ultraf.application import Application
from ultraf.responses import JSONResponse
from ultraf.studio.application import create_studio_app
from ultraf.studio.config import StudioConfig


def _build_studio():
    target = Application()
    target.get("/api/hello", lambda request: JSONResponse({"message": "hello"}))
    return create_studio_app(target_app=target, config=StudioConfig(authentication_required=False))


def test_logs_export_txt_returns_attachment():
    studio = _build_studio()

    async def scenario():
        req = __import__("ultraf").requests.Request("GET", "/studio/logs/export?format=txt")
        return await studio.handle(req)

    response = asyncio.run(scenario())
    assert response.status_code == 200
    assert response.media_type == "text/plain"
    assert "ultraf-server-logs.txt" in response.headers.get("content-disposition", "")


def test_logs_export_json_returns_structured():
    studio = _build_studio()

    async def scenario():
        req = __import__("ultraf").requests.Request("GET", "/studio/logs/export?format=json")
        return await studio.handle(req)

    response = asyncio.run(scenario())
    assert response.status_code == 200
    payload = json.loads(response.body)
    assert payload["format"] == "ultraf-server-logs"
    assert "count" in payload
    assert "logs" in payload
    assert isinstance(payload["logs"], list)


def test_logs_export_defaults_to_txt():
    studio = _build_studio()

    async def scenario():
        req = __import__("ultraf").requests.Request("GET", "/studio/logs/export")
        return await studio.handle(req)

    response = asyncio.run(scenario())
    assert response.status_code == 200
    assert response.media_type == "text/plain"
