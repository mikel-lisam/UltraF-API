"""Studio visual test definitions."""
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Assertion:
    type: str = "status"
    expected: Any = 200
    path: str | None = None
    operator: str = "equals"

    def to_dict(self) -> dict:
        return asdict(self)

@dataclass
class TestCase:
    name: str
    request: dict
    assertions: list[Assertion | dict] = field(default_factory=list)
    variables: dict[str, Any] = field(default_factory=dict)
    id: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)

@dataclass
class TestSuite:
    name: str
    tests: list[TestCase] = field(default_factory=list)
    environment: dict[str, Any] = field(default_factory=dict)
