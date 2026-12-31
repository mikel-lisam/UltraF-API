"""Postman collection import and export."""
import json


def export_postman(collections: list[dict], name: str = "UltraF Collection") -> dict:
    return {"info": {"name": name, "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
            "item": collections}

def import_postman(document: dict | str) -> list[dict]:
    if isinstance(document, str):
        document = json.loads(document)
    result = []
    def visit(items):
        for item in items:
            if "item" in item:
                visit(item["item"])
            elif "request" in item:
                request = item["request"]
                if isinstance(request, str):
                    result.append({"method": "GET", "url": request, "name": item.get("name", "Request")})
                else:
                    result.append({"method": request.get("method", "GET"), "url": request.get("url", {}).get("raw", "") if isinstance(request.get("url"), dict) else request.get("url", ""),
                                   "headers": request.get("header", []), "name": item.get("name", "Request")})
    visit(document.get("item", []))
    return result
