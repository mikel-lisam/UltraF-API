"""API explorer operations."""
from ...openapi import OpenAPIGenerator

def explore(app) -> dict:
    return OpenAPIGenerator(app).generate()

def routes(app) -> list[dict]:
    return [{"path": route.path, "methods": sorted(route.methods), "name": route.name} for route in app.routes]
