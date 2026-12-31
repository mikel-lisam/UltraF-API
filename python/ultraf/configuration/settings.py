"""Typed settings loaded from defaults, files, and environment variables."""
from dataclasses import dataclass, field, fields
from typing import Any
from .environment import get_env

@dataclass
class Settings:
    app_name: str = "ultraf"
    debug: bool = False
    host: str = "127.0.0.1"
    port: int = 8000
    workers: int = 1
    log_level: str = "INFO"
    database_url: str = "sqlite:///./ultraf.db"
    secret_key: str = "development-only-change-me"
    allowed_origins: list[str] = field(default_factory=list)
    trusted_hosts: list[str] = field(default_factory=list)

    @classmethod
    def from_env(cls, **overrides) -> "Settings":
        values = {}
        for item in fields(cls):
            value = get_env(item.name, None)
            if value is not None:
                if item.type in (int, "int"):
                    value = int(value)
                elif item.type in (bool, "bool"):
                    value = value.lower() in {"1", "true", "yes", "on"}
                elif item.type in (list[str], "list[str]"):
                    value = [part.strip() for part in value.split(",") if part.strip()]
                values[item.name] = value
        values.update(overrides)
        return cls(**values)

    def to_dict(self) -> dict[str, Any]:
        return {item.name: getattr(self, item.name) for item in fields(self)}
