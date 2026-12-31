from ultraf import Application
from ultraf.testing import TestClient


def test_health_probes():
    app = Application()
    @app.get("/health/live")
    def live():
        return {"status": "alive"}
    @app.get("/health/ready")
    def ready():
        return {"status": "ready"}
    client = TestClient(app)
    assert client.get("/health/live").json()["status"] == "alive"
    assert client.get("/health/ready").json()["status"] == "ready"
