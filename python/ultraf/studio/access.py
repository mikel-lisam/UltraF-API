"""Studio access policy."""
from dataclasses import dataclass


@dataclass
class AccessPolicy:
    authentication_required: bool = True
    allowed_roles: set[str] | None = None
    allow_local_only: bool = False

    def can_access(self, user=None, remote_addr: str | None = None) -> bool:
        authenticated = not self.authentication_required or user is not None
        authorized = self.allowed_roles is None or (
            user is not None and bool(user.roles & self.allowed_roles)
        )
        local = not self.allow_local_only or remote_addr in {"127.0.0.1", "::1"}
        return authenticated and authorized and local
