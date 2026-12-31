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


def test_middleware_handler_style_class_is_constructed_with_next():
    from ultraf import Application
    from ultraf.middleware import BaseMiddleware
    from ultraf.testing import TestClient

    class HandlerStyle(BaseMiddleware):
        def __init__(self, call_next):
            self.call_next = call_next

        async def __call__(self, request, call_next):
            return await self.call_next(request)

    app = Application()
    app.add_middleware(HandlerStyle)

    @app.get("/")
    def index():
        return {"ok": True}

    response = TestClient(app).get("/")
    assert response.status_code == 200


def test_middleware_constructor_typeerror_is_not_masked():
    from ultraf import Application
    from ultraf.middleware import BaseMiddleware

    class Broken(BaseMiddleware):
        def __init__(self, required_arg, extra=None):
            super().__init__()
            if required_arg == "boom":
                raise TypeError("constructor bug")

    app = Application()
    app.add_middleware(Broken, "boom")

    @app.get("/")
    def index():
        return {"ok": True}

    from ultraf.testing import TestClient

    client = TestClient(app)
    try:
        import pytest

        with pytest.raises(TypeError, match="constructor bug"):
            client.get("/")
    finally:
        client.close()
