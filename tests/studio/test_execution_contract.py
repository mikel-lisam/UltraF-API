"""Native execution honors path params, auth, variables, and timeouts."""
import asyncio

from ultraf import Application
from ultraf.studio import StudioConfig, create_studio_app
from ultraf.testing import TestClient


def _client(**config_kwargs):
    config_kwargs.setdefault("storage_path", ":memory:")
    config_kwargs.setdefault("authentication_required", False)
    target = Application()

    @target.get("/items/{item_id}")
    async def get_item(request):
        return {
            "item_id": request.path_params["item_id"],
            "authorization": request.headers.get("authorization"),
            "x_api_key": request.headers.get("x-api-key"),
            "x_token": request.headers.get("x-token"),
        }

    @target.get("/slow")
    async def slow(request):
        await asyncio.sleep(5)
        return {"done": True}

    app = create_studio_app(target_app=target, config=StudioConfig(**config_kwargs))
    return app, TestClient(app)


def test_path_parameters_are_substituted():
    _, client = _client()
    response = client.post(
        "/studio/execute",
        json={
            "method": "GET",
            "url": "/items/{item_id}",
            "pathParameters": {"item_id": "42"},
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["status_code"] == 200
    assert '"item_id": "42"' in payload["body"]


def test_authentication_and_variables_are_applied():
    _, client = _client()
    response = client.post(
        "/studio/execute",
        json={
            "method": "GET",
            "url": "/items/{item_id}",
            "pathParameters": {"item_id": "7"},
            "headers": {"x-token": "{{TOKEN}}"},
            "variables": {"TOKEN": "abc123"},
            "authentication": {"type": "bearer", "token": "sekret"},
        },
    )
    body = response.json()["body"]
    assert '"authorization": "Bearer sekret"' in body
    assert '"x_token": "abc123"' in body


def test_api_key_authentication_is_applied():
    _, client = _client()
    response = client.post(
        "/studio/execute",
        json={
            "method": "GET",
            "url": "/items/9",
            "authentication": {"type": "apiKey", "key": "x-api-key", "value": "k-1"},
        },
    )
    assert '"x_api_key": "k-1"' in response.json()["body"]


def test_environment_variables_resolve_server_side():
    app, client = _client()
    created = client.post(
        "/studio/environments",
        json={"name": "local", "variables": {"BASE": "/items"}},
    )
    assert created.status_code in {200, 201}
    environment_id = created.json()["id"]
    response = client.post(
        "/studio/execute",
        json={
            "method": "GET",
            "url": "{{BASE}}/{item_id}",
            "pathParameters": {"item_id": "3"},
            "environment_id": environment_id,
        },
    )
    assert response.status_code == 200
    assert '"item_id": "3"' in response.json()["body"]
    assert app is not None


def test_execution_times_out_instead_of_hanging():
    _, client = _client(max_execution_seconds=1)
    response = client.post(
        "/studio/execute", json={"method": "GET", "url": "/slow"}
    )
    assert response.status_code == 502
    assert "timed out" in response.json()["error"]


def test_browser_mode_is_refused_when_disabled():
    _, client = _client()
    response = client.post(
        "/studio/execute",
        json={
            "method": "GET",
            "url": "https://example.com/",
            "execution_mode": "browser",
        },
    )
    assert response.status_code == 400
    assert "Browser execution is disabled" in response.json()["detail"]
