"""API explorer operations."""
from ...openapi import OpenAPIGenerator


def explore(app) -> dict:
    return OpenAPIGenerator(app).generate()

def routes(app) -> list[dict]:
    return [route.to_dict() for route in app.routes]
