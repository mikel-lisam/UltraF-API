import pytest
from ultraf.studio import StudioConfig, create_studio_app


@pytest.fixture
def studio_app():
    return create_studio_app(config=StudioConfig(storage_path=":memory:", authentication_required=False))

@pytest.fixture
def studio_client(studio_app):
    from ultraf.testing import TestClient
    return TestClient(studio_app)
