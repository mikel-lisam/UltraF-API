"""Versioned route helpers."""
class VersionedRouter:
    def __init__(self, version: str, router) -> None:
        self.version = version.strip("/")
        self.router = router

    @property
    def prefix(self) -> str:
        return f"/v{self.version}"
