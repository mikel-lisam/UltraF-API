import pytest
from ultraf.exceptions import HTTPException
from ultraf.security import RequestLimits


def test_request_limits():
    limits = RequestLimits(max_body_bytes=2)
    assert limits.check_body(b"ab")
    with pytest.raises(HTTPException):
        limits.check_body(b"abc")


def test_request_limits_middleware_rejects_large_body():
    from ultraf import Application
    from ultraf.testing import TestClient

    app = Application(max_request_bytes=10)

    @app.post("/")
    async def index(request):
        return await request.json()

    client = TestClient(app)
    try:
        assert client.post("/", content=b"x" * 100).status_code == 413
    finally:
        client.close()


def test_header_limits_count_repeated_headers():
    from ultraf.requests import Headers
    from ultraf.security import RequestLimits

    limits = RequestLimits(max_header_bytes=30)
    # Raw construction keeps all repeated values; dict-style assignment would not.
    headers = Headers([("x-multi", "aa"), ("x-multi", "bb"), ("x-multi", "cc")])
    import pytest

    with pytest.raises(HTTPException):
        limits.check_headers(headers)
