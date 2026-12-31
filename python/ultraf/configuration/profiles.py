"""Named configuration profiles."""
from __future__ import annotations

from pathlib import Path

from .loader import load_settings
from .settings import Settings
from .validation import validate_settings

PROFILES = {
    "development": "configs/development.toml",
    "testing": "configs/testing.toml",
    "production": "configs/production.toml",
}


def load_profile(name: str, root: str | Path = ".", *, validate: bool = True) -> Settings:
    if name not in PROFILES:
        raise KeyError(name)
    settings = load_settings(Path(root) / PROFILES[name])
    return validate_settings(settings) if validate else settings


__all__ = ["PROFILES", "load_profile"]
