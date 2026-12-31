"""Studio access policy."""
from dataclasses import dataclass

@dataclass
class AccessPolicy:
    authentication_required: bool = True
    allowed_roles: set[str] | None = None
    allow_local_only: bool = False

    def can_access(self, user=None, remote_addr: str | None = None) -> bool:
        if self.authentication_required and user is None:
            return False
        if self.allowed_roles is not None and not (user and user.roles & self.allowed_roles):
            return False
        if self.allow_local_only and remote_addr not in {"127.0.0.1", "::1"}:
            return False
        return True
