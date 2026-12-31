"""Role and permission helpers."""
from dataclasses import dataclass, field


@dataclass
class Role:
    name: str
    permissions: set[str] = field(default_factory=set)

class PermissionSet(set):
    def require(self, *permissions: str) -> None:
        missing = set(permissions) - self
        if missing:
            raise PermissionError(f"Missing permissions: {', '.join(sorted(missing))}")
