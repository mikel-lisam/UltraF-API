"""OpenAPI import/export helpers."""
import json


def export_openapi(app) -> dict:
    from ...openapi import OpenAPIGenerator
    return OpenAPIGenerator(app).generate()

def import_openapi(document: dict | str) -> list[dict]:
    if isinstance(document, str):
        document = json.loads(document)
    requests = []
    for path, operations in document.get("paths", {}).items():
        for method, operation in operations.items():
            if method.lower() not in {"get", "post", "put", "patch", "delete", "head", "options"}:
                continue
            requests.append({"method": method.upper(), "url": path, "name": operation.get("operationId", f"{method} {path}")})
    return requests
