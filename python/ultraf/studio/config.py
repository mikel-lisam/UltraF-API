"""Studio configuration."""
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class StudioConfig:
    enabled: bool = True
    host: str = "127.0.0.1"
    port: int = 8000
    storage_path: str = "./var/studio.db"
    authentication_required: bool = True
    allowed_origins: list[str] = field(default_factory=lambda: ["http://localhost:5173"])
    max_execution_seconds: int = 30
    max_response_bytes: int = 1024 * 1024
    browser_execution_enabled: bool = False
    native_execution_enabled: bool = True

    def storage_file(self) -> Path:
        if self.storage_path == ":memory:":
            return Path(":memory:")
        path = Path(self.storage_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path
