"""Reusable application fixtures."""
import pytest
from ultraf import Application


@pytest.fixture
def sample_app():
    app = Application()
    @app.get("/")
    def index():
        return {"ok": True}
    return app

@pytest.fixture
def empty_app():
    return Application()
