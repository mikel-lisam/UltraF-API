from ultraf import Application
from ultraf.middleware import RequestIDMiddleware, SecurityHeadersMiddleware
from ultraf.testing import TestClient

def test_middleware_adds_headers():
    app = Application()
    app.add_middleware(RequestIDMiddleware)
    app.add_middleware(SecurityHeadersMiddleware)
    @app.get("/")
    def index():
        return {"ok": True}
    response = TestClient(app).get("/")
    assert response.headers["x-request-id"]
    assert response.headers["x-content-type-options"] == "nosniff"
