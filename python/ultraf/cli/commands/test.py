"""Run the test suite."""
def run(path: str = "tests", *args) -> int:
    import pytest
    return pytest.main([path, *args])
