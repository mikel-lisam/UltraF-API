"""Authorization policies."""
from .authentication import User


class AuthorizationPolicy:
    def __init__(self, required_roles=None, required_permissions=None) -> None:
        self.required_roles = set(required_roles or [])
        self.required_permissions = set(required_permissions or [])

    def check(self, user: User | None) -> bool:
        if user is None:
            return False
        roles = user.roles or set()
        permissions = user.metadata.get("permissions", set()) if user.metadata else set()
        return self.required_roles <= roles and self.required_permissions <= set(permissions)

def require_roles(*roles: str):
    def decorator(endpoint):
        endpoint.__ultraf_roles__ = set(roles)
        return endpoint
    return decorator
