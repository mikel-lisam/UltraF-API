"""Generate an OpenAPI document from UltraF routes."""
import re
from .schema import OpenAPISchema

class OpenAPIGenerator:
    def __init__(self, app, title: str | None = None, version: str | None = None) -> None:
        self.app = app
        self.title = title or app.title
        self.version = version or app.version

    def generate(self) -> dict:
        schema = OpenAPISchema(info={"title": self.title, "version": self.version})
        for route in self.app.routes:
            if not route.include_in_schema:
                continue
            path = re.sub(r"\{([A-Za-z_][A-Za-z0-9_]*)(?::[A-Za-z]+)?\}", r"{\1}", route.path)
            operations = schema.paths.setdefault(path, {})
            for method in sorted(route.methods):
                operations[method.lower()] = {
                    "operationId": f"{route.name}_{method.lower()}",
                    "responses": {"200": {"description": "Successful response"}},
                }
                for parameter in route.param_converters:
                    operations[method.lower()].setdefault("parameters", []).append({
                        "name": parameter, "in": "path", "required": True,
                        "schema": {"type": "integer" if route.param_converters[parameter] == "int" else "string"},
                    })
        return schema.to_dict()

    def json(self, **kwargs) -> str:
        import json
        return json.dumps(self.generate(), **kwargs)

__all__ = ["OpenAPIGenerator"]
