"""Assertion helpers for test responses."""
def assert_status(response, expected: int) -> None:
    assert response.status_code == expected, f"Expected {expected}, got {response.status_code}: {response.text}"

def assert_json(response, expected) -> None:
    assert response.json() == expected

def assert_header(response, name: str, value: str) -> None:
    assert response.headers.get(name.lower()) == value
