"""Studio API data schemas."""
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class RequestDefinition:
    method: str = "GET"
    url: str = "/"
    headers: dict[str, str] = field(default_factory=dict)
    query: dict[str, Any] = field(default_factory=dict)
    body: Any = None
    name: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)

@dataclass
class Collection:
    id: str
    name: str
    requests: list[RequestDefinition] = field(default_factory=list)
    description: str = ""

@dataclass
class Environment:
    id: str
    name: str
    variables: dict[str, str] = field(default_factory=dict)

@dataclass
class TestDefinition:
    id: str
    name: str
    request: RequestDefinition
    assertions: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)
