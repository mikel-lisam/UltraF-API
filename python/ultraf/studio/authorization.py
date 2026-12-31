"""Studio role-based authorization."""
from .access import AccessPolicy

class StudioAuthorizer:
    def __init__(self, policy: AccessPolicy | None = None) -> None:
        self.policy = policy or AccessPolicy()

    def authorize(self, user, resource: str = "studio") -> bool:
        if not self.policy.can_access(user):
            return False
        if resource == "admin" and user and "admin" not in (user.roles or set()):
            return False
        return True

    def require(self, user, resource: str = "studio") -> None:
        from .exceptions import StudioPermissionDenied
        if not self.authorize(user, resource):
            raise StudioPermissionDenied()
