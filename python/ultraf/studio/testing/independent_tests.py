"""Independent test case normalization."""
from .definitions import TestCase


def independent_test(test: dict | TestCase) -> TestCase:
    if isinstance(test, TestCase):
        return test
    return TestCase(name=test.get("name", "test"), request=test.get("request", {}),
                    assertions=test.get("assertions", []), variables=test.get("variables", {}))
