"""Authentication primitives."""
from dataclasses import dataclass
from typing import Any, Protocol


@dataclass
class User:
    id: str
    username: str | None = None
    roles: set[str] | None = None
    metadata: dict[str, Any] | None = None

@dataclass
class AuthenticationResult:
    authenticated: bool
    user: User | None = None
    detail: str = ""

class Authenticator(Protocol):
    async def authenticate(self, request) -> AuthenticationResult: ...
