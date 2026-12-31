"""Convert Studio results to pytest assertions."""
from .runners import TestRunResult


def assert_result(result: TestRunResult) -> None:
    assert result.passed, result.error or f"Test {result.name} failed"

def pytest_generate_tests(metafunc, tests) -> None:
    metafunc.parametrize("test_case", tests, ids=[test.name for test in tests])
