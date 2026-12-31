"""Fluent visual test builder."""
from .definitions import Assertion, TestCase


class TestBuilder:
    def __init__(self, name: str = "Untitled test") -> None:
        self.test = TestCase(name=name, request={"method": "GET", "url": "/"})

    def method(self, method: str):
        self.test.request["method"] = method.upper()
        return self

    def url(self, url: str):
        self.test.request["url"] = url
        return self

    def header(self, name: str, value: str):
        self.test.request.setdefault("headers", {})[name] = value
        return self

    def body(self, body):
        self.test.request["body"] = body
        return self

    def assert_status(self, status: int):
        self.test.assertions.append(Assertion("status", status))
        return self

    def assert_json(self, expected, path: str | None = None):
        self.test.assertions.append(Assertion("json_path" if path else "json", expected, path))
        return self

    def assert_header(self, name: str, value: str):
        self.test.assertions.append(Assertion("header", value, name))
        return self

    def build(self) -> TestCase:
        return self.test
