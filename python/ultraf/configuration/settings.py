"""Typed settings loaded from defaults, files, and environment variables."""
from __future__ import annotations

import os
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
    environment: str = "development"
    secure_cookies: bool = True
    csrf_enabled: bool = True
    rate_limit_requests: int = 0
    rate_limit_window_seconds: int = 60
    max_request_bytes: int = 10 * 1024 * 1024
    max_header_bytes: int = 64 * 1024
    allow_private_networks: bool = False

    @classmethod
    def environment_values(cls) -> dict[str, Any]:
        """Read ULTRAF_* values without applying dataclass defaults."""
        values: dict[str, Any] = {}
        for item in fields(cls):
            value = get_env(item.name, None)
            if value is None and item.name == "database_url":
                # DATABASE_URL is a common platform convention; ULTRAF_* remains
                # the preferred, explicit UltraF variable.
                value = os.getenv("DATABASE_URL")
            if value is None and item.name == "environment":
                value = os.getenv("ULTRAF_ENV")
            if value is None:
                continue
            if item.type in (int, "int"):
                try:
                    value = int(value)
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"{item.name} must be an integer") from exc
            elif item.type in (bool, "bool"):
                normalized = str(value).lower()
                if normalized not in {"1", "0", "true", "false", "yes", "no", "on", "off"}:
                    raise ValueError(f"{item.name} must be a boolean")
                value = normalized in {"1", "true", "yes", "on"}
            elif item.type in (list[str], "list[str]"):
                value = [part.strip() for part in str(value).split(",") if part.strip()]
            values[item.name] = value
        return values

    @classmethod
    def from_env(cls, **overrides) -> Settings:
        values = cls.environment_values()
        values.update(overrides)
        return cls(**values)

    def to_dict(self) -> dict[str, Any]:
        return {item.name: getattr(self, item.name) for item in fields(self)}


__all__ = ["Settings"]
