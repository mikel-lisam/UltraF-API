"""Named configuration profiles."""
from __future__ import annotations

from pathlib import Path
from .loader import load_settings
from .settings import Settings

PROFILES = {"development": "configs/development.toml", "testing": "configs/testing.toml", "production": "configs/production.toml"}

def load_profile(name: str, root: str | Path = ".") -> Settings:
    if name not in PROFILES:
        raise KeyError(name)
    return load_settings(Path(root) / PROFILES[name])
