"""Environment variable loading."""
import os

_PREFIX = "ULTRAF_"

def get_env(name: str, default=None):
    return os.getenv(name if name.startswith(_PREFIX) else _PREFIX + name.upper(), default)

def load_environment(prefix: str = _PREFIX) -> dict[str, str]:
    return {key: value for key, value in os.environ.items() if key.startswith(prefix)}

def env_bool(name: str, default: bool = False) -> bool:
    value = get_env(name)
    if value is None:
        return default
    return value.lower() in {"1", "true", "yes", "on"}

def env_int(name: str, default: int = 0) -> int:
    value = get_env(name)
    return int(value) if value is not None else default
