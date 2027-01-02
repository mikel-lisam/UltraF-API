"""Studio settings operations."""
from ..config import StudioConfig

# Keys the settings endpoint may report or change.  ``secret_key`` is
# writable (used to sign CSRF/session tokens) but deliberately never
# returned to clients.  ``storage_path`` is reported but not writable at
# runtime: the live store is already bound to the path it was opened with.
_BOOLEAN_KEYS = frozenset({
    "enabled",
    "authentication_required",
    "browser_execution_enabled",
    "native_execution_enabled",
    "csrf_enabled",
})
_INTEGER_KEYS = {
    "max_history": (0, None),
    "max_response_bytes": (1, None),
    "max_execution_seconds": (1, None),
    "port": (1, 65535),
}
_STRING_KEYS = frozenset({"host", "secret_key"})
_LIST_KEYS = frozenset({"allowed_origins", "allowed_origin_patterns"})


def get_settings(config: StudioConfig | None = None) -> dict:
    config = config or StudioConfig()
    return {
        "enabled": config.enabled,
        "authentication_required": config.authentication_required,
        "browser_execution_enabled": config.browser_execution_enabled,
        "native_execution_enabled": config.native_execution_enabled,
        "csrf_enabled": config.csrf_enabled,
        "max_history": config.max_history,
        "max_response_bytes": config.max_response_bytes,
        "max_execution_seconds": config.max_execution_seconds,
        "host": config.host,
        "port": config.port,
        "allowed_origins": list(config.allowed_origins),
        "allowed_origin_patterns": list(config.allowed_origin_patterns),
        "storage_path": config.storage_path,
    }


def update_settings(config: StudioConfig, values: dict) -> StudioConfig:
    """Apply a validated partial update to ``config``.

    Raises ValueError for unknown keys or wrongly-typed/out-of-range values
    so the HTTP layer can answer 400 instead of silently corrupting config.
    """
    if not isinstance(values, dict):
        raise ValueError("Settings update must be an object")
    for key, value in values.items():
        if key in _BOOLEAN_KEYS:
            if not isinstance(value, bool):
                raise ValueError(f"Setting {key!r} must be a boolean")
        elif key in _INTEGER_KEYS:
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"Setting {key!r} must be an integer")
            low, high = _INTEGER_KEYS[key]
            if value < low or (high is not None and value > high):
                raise ValueError(f"Setting {key!r} is out of range")
        elif key in _STRING_KEYS:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Setting {key!r} must be a non-empty string")
        elif key in _LIST_KEYS:
            if not isinstance(value, list) or not all(
                isinstance(item, str) for item in value
            ):
                raise ValueError(f"Setting {key!r} must be a list of strings")
        else:
            raise ValueError(f"Unknown Studio setting: {key}")
        setattr(config, key, value)
    return config
