"""Execution resource limits."""
from dataclasses import dataclass


@dataclass
class ExecutionLimits:
    max_response_bytes: int = 1024 * 1024
    max_request_bytes: int = 1024 * 1024
    max_execution_seconds: float = 30

    def check_request(self, body: bytes | int) -> None:
        size = len(body) if isinstance(body, bytes) else body
        if size > self.max_request_bytes:
            raise ValueError("Request exceeds execution limit")
