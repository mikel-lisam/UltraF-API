"""TOML configuration loader."""
from pathlib import Path
import tomllib
from .settings import Settings

def load_toml(path: str | Path) -> dict:
    with Path(path).open("rb") as handle:
        return tomllib.load(handle)

def load_settings(path: str | Path | None = None, **overrides) -> Settings:
    values = {}
    if path:
        data = load_toml(path)
        app = data.get("app", {})
        values.update({"app_name": app.get("name", "ultraf"), "debug": app.get("debug", False),
                       "host": app.get("host", "127.0.0.1"), "port": app.get("port", 8000),
                       "workers": app.get("workers", 1)})
        database = data.get("database", {})
        if "url" in database:
            values["database_url"] = database["url"]
        logging = data.get("logging", {})
        if "level" in logging:
            values["log_level"] = logging["level"]
    values.update(overrides)
    return Settings(**values)
