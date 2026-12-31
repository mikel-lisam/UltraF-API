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
