"""Execution security policy."""
from dataclasses import dataclass, field

from .allowlist import Allowlist


@dataclass
class ExecutionPolicy:
    allowed_hosts: list[str] = field(default_factory=list)
    allowed_origins: list[str] = field(default_factory=list)
    max_response_bytes: int = 1024 * 1024
    timeout_seconds: float = 30
    allow_credentials: bool = False
    browser_enabled: bool = False
    native_enabled: bool = True

    def allowlist(self) -> Allowlist:
        return Allowlist(self.allowed_hosts, self.allowed_origins)

    def validate(self, url: str) -> None:
        self.allowlist().require(url)
