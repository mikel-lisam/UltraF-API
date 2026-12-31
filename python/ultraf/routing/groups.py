"""Route groups with shared prefixes and dependencies."""
from .router import Router


class APIRouter(Router):
    def __init__(self, prefix: str = "", tags=None, dependencies=None) -> None:
        super().__init__(prefix)
        self.tags = list(tags or [])
        self.dependencies = list(dependencies or [])

    def group(self, prefix: str = "") -> Router:
        return APIRouter(prefix=self.prefix + prefix, tags=self.tags, dependencies=self.dependencies)
