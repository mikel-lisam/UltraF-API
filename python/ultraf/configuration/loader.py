"""TOML configuration loading with environment expansion and precedence."""
from __future__ import annotations

import os
import re
import tomllib
from pathlib import Path
from typing import Any

from .settings import Settings

_VARIABLE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


def load_toml(path: str | Path) -> dict:
    with Path(path).open("rb") as handle:
        return tomllib.load(handle)


def _expand_variables(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _expand_variables(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_expand_variables(item) for item in value]
    if not isinstance(value, str):
        return value

    def replace(match: re.Match) -> str:
        name = match.group(1)
        aliases = {
            "DATABASE_URL": "ULTRAF_DATABASE_URL",
            "ULTRAF_DATABASE_URL": "DATABASE_URL",
        }
        if name not in os.environ and name in aliases and aliases[name] in os.environ:
            name = aliases[name]
        if name not in os.environ:
            raise ValueError(f"Environment variable {match.group(1)} is required by the configuration")
        return os.environ[name]

    return _VARIABLE.sub(replace, value)


def load_settings(path: str | Path | None = None, **overrides) -> Settings:
    """Load settings in defaults < file < environment < overrides order."""
    file_values: dict[str, Any] = {}
    if path:
        data = load_toml(path)
        app = data.get("app", {})
        file_values.update(
            {
                "app_name": app.get("name", "ultraf"),
                "debug": app.get("debug", False),
                "host": app.get("host", "127.0.0.1"),
                "port": app.get("port", 8000),
                "workers": app.get("workers", 1),
                "environment": app.get("environment", "development"),
            }
        )
        database = data.get("database", {})
        if "url" in database:
            file_values["database_url"] = database["url"]
        logging = data.get("logging", {})
        if "level" in logging:
            file_values["log_level"] = logging["level"]
        security = data.get("security", {})
        for key in (
            "allowed_origins",
            "trusted_hosts",
            "secret_key",
            "secure_cookies",
            "csrf_enabled",
            "rate_limit_requests",
            "rate_limit_window_seconds",
            "max_request_bytes",
            "max_header_bytes",
            "allow_private_networks",
        ):
            if key in security:
                file_values[key] = security[key]

    # Environment values are deliberately applied after file values, while
    # explicit Python overrides remain the highest-precedence source.
    values = {**file_values, **Settings.environment_values(), **overrides}
    # Expand only after merging so an explicit override can replace a required
    # placeholder without unnecessarily demanding that environment variable.
    values = {key: _expand_variables(value) for key, value in values.items()}
    return Settings(**values)


__all__ = ["load_settings", "load_toml"]
