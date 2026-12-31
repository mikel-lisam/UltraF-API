"""Studio settings operations."""
from ..config import StudioConfig


def get_settings(config: StudioConfig | None = None) -> dict:
    config = config or StudioConfig()
    return {"enabled": config.enabled, "authentication_required": config.authentication_required,
            "browser_execution_enabled": config.browser_execution_enabled,
            "native_execution_enabled": config.native_execution_enabled}

def update_settings(config: StudioConfig, values: dict) -> StudioConfig:
    for key, value in values.items():
        if hasattr(config, key):
            setattr(config, key, value)
    return config
