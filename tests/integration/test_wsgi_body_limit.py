"""Tests for the WSGI adapter request-body size limit."""
from ultraf import Application
from ultraf.interfaces.wsgi import WSGIAdapter


def test_wsgi_adapter_rejects_oversized_body():
    """A body exceeding max_request_bytes returns 413 before being read."""
    app = Application(max_request_bytes=1024)
    adapter = WSGIAdapter(app)

    oversized = b"x" * 2048

    status_holder = {}

    def start_response(status, headers):
        status_holder["status"] = status
        status_holder["headers"] = headers

    environ = {
        "REQUEST_METHOD": "POST",
        "PATH_INFO": "/echo",
        "QUERY_STRING": "",
        "CONTENT_LENGTH": str(len(oversized)),
        "wsgi.input": type("FakeInput", (), {"read": lambda self, n: oversized})(),
    }

    try:
        body_iter = adapter(environ, start_response)
        assert status_holder["status"].startswith("413")
        assert b"Request body too large" in b"".join(body_iter)
    finally:
        adapter.close()


def test_wsgi_adapter_allows_body_under_limit():
    app = Application(max_request_bytes=1024)
    adapter = WSGIAdapter(app)

    small = b"hello"

    status_holder = {}
    body_holder = {}

    def start_response(status, headers):
        status_holder["status"] = status

    @app.post("/echo")
    async def echo(request):
        return {"body": (await request.body()).decode()}

    environ = {
        "REQUEST_METHOD": "POST",
        "PATH_INFO": "/echo",
        "QUERY_STRING": "",
        "CONTENT_LENGTH": str(len(small)),
        "wsgi.input": type("FakeInput", (), {"read": lambda self, n: small})(),
    }

    try:
        body_iter = adapter(environ, start_response)
        assert status_holder["status"].startswith("200")
        assert b"hello" in b"".join(body_iter)
    finally:
        adapter.close()
