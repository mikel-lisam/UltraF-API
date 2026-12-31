"""Execution result value object."""
import json
from dataclasses import dataclass, field


@dataclass
class ExecutionResult:
    status_code: int = 0
    headers: dict[str, str] = field(default_factory=dict)
    body: bytes = b""
    elapsed_ms: float = 0
    error: str | None = None
    request_id: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None and 200 <= self.status_code < 400

    @property
    def text(self) -> str:
        return self.body.decode("utf-8", errors="replace")

    def json(self):
        return json.loads(self.body)

    def to_dict(self) -> dict:
        return {"status_code": self.status_code, "headers": self.headers,
                "body": self.text, "elapsed_ms": self.elapsed_ms,
                "error": self.error, "request_id": self.request_id}
