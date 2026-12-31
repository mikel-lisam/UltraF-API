import pytest
from ultraf.testing import AsyncClient, TestClient


@pytest.fixture
def test_client(sample_app):
    return TestClient(sample_app)

@pytest.fixture
def async_test_client(sample_app):
    return AsyncClient(sample_app)
