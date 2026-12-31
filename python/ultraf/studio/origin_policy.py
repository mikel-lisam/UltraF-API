"""Studio origin allowlist."""

class OriginPolicy:
    def __init__(self, allowed_origins=None) -> None:
        self.allowed_origins = set(allowed_origins or [])

    def allows(self, origin: str | None) -> bool:
        if not origin:
            return True
        if "*" in self.allowed_origins:
            return True
        return origin in self.allowed_origins

    def validate(self, origin: str | None) -> None:
        from .exceptions import StudioPermissionDenied
        if not self.allows(origin):
            raise StudioPermissionDenied("Origin is not allowed")
