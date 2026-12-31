"""Shared pytest configuration and fixtures."""
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
PYTHON = ROOT / "python"
if str(PYTHON) not in sys.path:
    sys.path.insert(0, str(PYTHON))

import pytest  # noqa: E402
from ultraf import Application  # noqa: E402

# Register the reusable fixture modules from tests/fixtures.
TEST_DIR = Path(__file__).parent
if str(TEST_DIR) not in sys.path:
    sys.path.insert(0, str(TEST_DIR))
from fixtures.applications import empty_app, sample_app  # noqa: F401,E402
from fixtures.clients import async_test_client, test_client  # noqa: F401,E402
from fixtures.databases import database  # noqa: F401,E402
from fixtures.payloads import invalid_payload, user_payload  # noqa: F401,E402
from fixtures.security import api_keys, jwt, rate_limiter  # noqa: F401,E402
from fixtures.studio import studio_app, studio_client  # noqa: F401,E402


@pytest.fixture
def app():
    application = Application(title="Test application")

    @application.get("/")
    def index():
        return {"message": "hello"}

    @application.get("/items/{item_id:int}")
    def item(item_id: int):
        return {"id": item_id}

    @application.post("/echo", methods=["POST"])
    async def echo(request):
        return await request.json()

    return application

@pytest.fixture
def client(app):
    from ultraf.testing import TestClient
    return TestClient(app)
