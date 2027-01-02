"""Streaming responses must deliver their body through every adapter."""
import io

import pytest
from ultraf import Application
from ultraf.exceptions import HTTPException
from ultraf.interfaces.wsgi import WSGIAdapter
from ultraf.responses import FileResponse, SSEResponse, StreamingResponse
from ultraf.testing import TestClient


def _app():
    app = Application()

    @app.get("/sync")
    async def sync_stream(request):
        return StreamingResponse(iter([b"hello ", b"world"]))

    @app.get("/async")
    async def async_stream(request):
        async def gen():
            yield b"async "
            yield "body"

        return StreamingResponse(gen())

    @app.get("/sse")
    async def sse(request):
        return SSEResponse({"temp": 21})

    return app


def test_testclient_materializes_sync_and_async_streams():
    client = TestClient(_app())
    assert client.get("/sync").text == "hello world"
    assert client.get("/async").text == "async body"
    assert client.get("/sse").text == 'data: {"temp": 21}\n\n'


def _wsgi_call(adapter, path):
    environ = {
        "REQUEST_METHOD": "GET",
        "PATH_INFO": path,
        "QUERY_STRING": "",
        "CONTENT_LENGTH": "0",
        "wsgi.input": io.BytesIO(b""),
        "SERVER_NAME": "t",
        "SERVER_PORT": "80",
        "wsgi.url_scheme": "http",
    }
    return b"".join(adapter(environ, lambda status, headers: None))


def test_wsgi_adapter_streams_sync_and_async_bodies():
    adapter = WSGIAdapter(_app())
    try:
        assert _wsgi_call(adapter, "/sync") == b"hello world"
        assert _wsgi_call(adapter, "/async") == b"async body"
    finally:
        adapter.close()


def test_file_response_streams_with_content_length(tmp_path):
    target = tmp_path / "data.txt"
    target.write_bytes(b"file-bytes" * 100)
    app = Application()

    @app.get("/file")
    async def download(request):
        return FileResponse(target)

    response = TestClient(app).get("/file")
    assert response.status_code == 200
    assert response.headers["content-length"] == str(len(b"file-bytes" * 100))
    assert response.body == b"file-bytes" * 100

    with pytest.raises(HTTPException) as excinfo:
        FileResponse(tmp_path / "missing.txt")
    assert excinfo.value.status_code == 404
