from ultraf import Application
from ultraf.testing import TestClient


def test_http_semantics():
    app = Application()
    @app.get("/")
    def index():
        return {"ok": True}
    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
