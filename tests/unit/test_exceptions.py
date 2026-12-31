from ultraf import Application, HTTPException
from ultraf.testing import TestClient


def test_http_exception_response():
    app = Application()
    @app.get("/error")
    def error():
        raise HTTPException(418, "Teapot")
    response = TestClient(app).get("/error")
    assert response.status_code == 418
    assert response.json()["detail"] == "Teapot"

def test_custom_exception_handler():
    app = Application()
    @app.get("/error")
    def error():
        raise ValueError("bad")
    async def handler(request, exc):
        from ultraf.responses import JSONResponse
        return JSONResponse({"handled": str(exc)}, status_code=400)
    app.add_exception_handler(ValueError, handler)
    assert TestClient(app).get("/error").status_code == 400
