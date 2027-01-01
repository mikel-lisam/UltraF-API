"""OpenAPI schema value objects."""
from dataclasses import dataclass, field


@dataclass
class OpenAPISchema:
    openapi: str = "3.1.0"
    info: dict = field(default_factory=lambda: {"title": "UltraF API", "version": "0.1.1"})
    paths: dict = field(default_factory=dict)
    components: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {"openapi": self.openapi, "info": self.info, "paths": self.paths, "components": self.components}
