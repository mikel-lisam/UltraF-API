from ultraf import Application
from ultraf.testing import TestClient


def test_application_routes_and_state():
    app = Application()
    app.state["name"] = "demo"
    @app.get("/")
    def index():
        return {"name": app.state["name"]}
    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert response.json() == {"name": "demo"}

def test_not_found_and_method_not_allowed(app, client):
    assert client.get("/missing").status_code == 404
    assert client.post("/").status_code == 405

def test_lifespan_hooks(app):
    called = []
    @app.on_event("startup")
    def startup():
        called.append("startup")
    @app.on_event("shutdown")
    def shutdown():
        called.append("shutdown")
    from ultraf.testing import TestClient
    TestClient(app).get("/")
    assert called == ["startup", "shutdown"]


def test_test_client_raises_unhandled_exceptions_by_default():
    app = Application()

    @app.get("/boom")
    def boom():
        raise ValueError("kaboom")

    import pytest
    from ultraf.testing import TestClient

    client = TestClient(app)
    try:
        with pytest.raises(ValueError, match="kaboom"):
            client.get("/boom")
    finally:
        client.close()


def test_test_client_returns_500_when_raise_server_exceptions_disabled():
    app = Application()

    @app.get("/boom")
    def boom():
        raise ValueError("kaboom")

    from ultraf.testing import TestClient

    client = TestClient(app, raise_server_exceptions=False)
    try:
        response = client.get("/boom")
        assert response.status_code == 500
    finally:
        client.close()


def test_http_exceptions_are_still_responses_with_raise_enabled():
    app = Application()

    @app.get("/guarded")
    def guarded():
        from ultraf.exceptions import HTTPException

        raise HTTPException(429, "Rate limit exceeded", headers={"retry-after": "60"})

    from ultraf.testing import TestClient

    client = TestClient(app)
    try:
        response = client.get("/guarded")
        assert response.status_code == 429
        assert response.headers["retry-after"] == "60"
    finally:
        client.close()
