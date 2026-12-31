from ultraf.security import RateLimiter


def test_rate_limiter():
    limiter = RateLimiter(requests=2)
    assert limiter.allow("client")
    assert limiter.allow("client")
    assert not limiter.allow("client")


def test_rate_limit_middleware_returns_429_with_retry_after():
    from ultraf import Application
    from ultraf.testing import TestClient

    app = Application(rate_limit_requests=2, rate_limit_window_seconds=60)

    @app.get("/")
    def index():
        return {"ok": True}

    client = TestClient(app)
    try:
        assert client.get("/").status_code == 200
        assert client.get("/").status_code == 200
        response = client.get("/")
        assert response.status_code == 429
        assert response.headers["retry-after"] == "60"
    finally:
        client.close()
