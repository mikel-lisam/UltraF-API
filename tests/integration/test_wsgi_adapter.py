from io import BytesIO

from ultraf import Application
from ultraf.interfaces.wsgi import WSGIAdapter


def test_wsgi_adapter():
    app = Application()
    @app.get("/")
    def index():
        return {"ok": True}
    statuses = []
    environ = {"REQUEST_METHOD": "GET", "PATH_INFO": "/", "QUERY_STRING": "", "wsgi.input": BytesIO(b""), "CONTENT_LENGTH": "0"}
    body = b"".join(WSGIAdapter(app)(environ, lambda status, headers: statuses.append(status)))
    assert statuses[0].startswith("200")
    assert b"ok" in body
