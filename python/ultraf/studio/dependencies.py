"""Studio dependency providers."""
from .config import StudioConfig
from .storage.sqlite import StudioStore


def get_config() -> StudioConfig:
    return StudioConfig()

def get_store(config: StudioConfig | None = None) -> StudioStore:
    return StudioStore((config or get_config()).storage_path)
