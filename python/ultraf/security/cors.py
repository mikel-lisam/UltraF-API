"""CORS policy value object."""
from dataclasses import dataclass, field


@dataclass
class CORSPolicy:
    allow_origins: list[str] = field(default_factory=list)
    allow_methods: list[str] = field(default_factory=lambda: ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
    allow_headers: list[str] = field(default_factory=lambda: ["content-type", "authorization"])
    allow_credentials: bool = False

    def allows(self, origin: str) -> bool:
        return "*" in self.allow_origins or origin in self.allow_origins
