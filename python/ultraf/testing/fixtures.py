"""Pytest fixture helpers (import pytest only when used)."""
def app_fixture(app):
    import pytest
    return pytest.fixture(lambda: app)

def client_fixture(app):
    import pytest

    from .client import Client
    return pytest.fixture(lambda: Client(app))
