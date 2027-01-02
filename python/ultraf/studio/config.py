"""Studio configuration."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _env_list(name: str) -> list[str]:
    raw = os.environ.get(name, "")
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass
class StudioConfig:
    enabled: bool = True
    host: str = "127.0.0.1"
    port: int = 8000
    storage_path: str = "./var/studio.db"
    authentication_required: bool = True
    allowed_origins: list[str] = field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )
    # Wildcard-suffix origin patterns such as "*.example.com" or
    # "https://*.e2b.app" for tunnelled/preview development hosts.
    allowed_origin_patterns: list[str] = field(default_factory=list)
    max_execution_seconds: int = 30
    max_response_bytes: int = 1024 * 1024
    max_history: int = 1000
    browser_execution_enabled: bool = False
    native_execution_enabled: bool = True
    # CSRF tokens protect state-changing Studio routes when authentication is
    # enabled.  ``secret_key`` signs the tokens and must be changed for any
    # non-local deployment.
    csrf_enabled: bool = True
    secret_key: str = "development-only-change-me"

    def storage_file(self) -> Path:
        if self.storage_path == ":memory:":
            return Path(":memory:")
        path = Path(self.storage_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def backups_dir(self) -> Path:
        """Directory that holds server-side Studio backups."""
        if self.storage_path == ":memory:":
            path = Path("./var/backups")
        else:
            path = Path(self.storage_path).parent / "backups"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @classmethod
    def from_env(cls, *, development: bool = False, **overrides) -> StudioConfig:
        """Build a config from ``ULTRAF_STUDIO_*`` environment variables.

        Development mode (``ultraf dev``) defaults authentication off for
        loopback use; production defaults it on and requires credentials
        via ``ULTRAF_STUDIO_USERNAME``/``ULTRAF_STUDIO_PASSWORD`` (enforced
        when the Studio application is constructed).
        """
        values: dict = {
            "storage_path": os.environ.get("ULTRAF_STUDIO_DB", "./var/studio.db"),
            "authentication_required": False
            if development
            else os.environ.get("ULTRAF_STUDIO_AUTH_REQUIRED", "true").lower()
            not in {"0", "false", "no", "off"},
            "browser_execution_enabled": os.environ.get(
                "ULTRAF_STUDIO_BROWSER_EXECUTION", "false"
            ).lower()
            in {"1", "true", "yes", "on"},
            "secret_key": os.environ.get(
                "ULTRAF_STUDIO_SECRET_KEY", "development-only-change-me"
            ),
        }
        origins = _env_list("ULTRAF_STUDIO_ALLOWED_ORIGINS")
        if origins:
            values["allowed_origins"] = origins
        patterns = _env_list("ULTRAF_STUDIO_ALLOWED_ORIGIN_PATTERNS")
        if patterns:
            values["allowed_origin_patterns"] = patterns
        values.update(overrides)
        return cls(**values)
