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
