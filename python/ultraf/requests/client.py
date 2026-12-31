"""Small HTTP client result used by integrations."""
from dataclasses import dataclass
from typing import Any


@dataclass
class ClientResponse:
    status_code: int
    headers: dict[str, str]
    content: bytes

    @property
    def text(self) -> str:
        return self.content.decode("utf-8", errors="replace")

    def json(self) -> Any:
        import json
        return json.loads(self.content)
