"""OpenAPI schema operations."""
from ...openapi import OpenAPIGenerator


def app_schema(app) -> dict:
    return OpenAPIGenerator(app).generate()
