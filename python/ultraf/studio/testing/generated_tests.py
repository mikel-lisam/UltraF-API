"""Generate test definitions from requests."""
from .definitions import Assertion, TestCase


def generate_test(request: dict, name: str | None = None) -> TestCase:
    return TestCase(name or f"{request.get('method', 'GET')} {request.get('url', '/')}", request,
                    [Assertion("status", 200)])

def generate_tests(requests: list[dict]) -> list[TestCase]:
    return [generate_test(request) for request in requests]
