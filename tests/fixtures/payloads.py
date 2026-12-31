"""Common JSON payloads."""
import pytest


@pytest.fixture
def user_payload():
    return {"name": "Ada", "email": "ada@example.com", "age": 36}

@pytest.fixture
def invalid_payload():
    return {"name": ""}
