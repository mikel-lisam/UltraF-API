"""OpenAPI security scheme helpers."""
def api_key_scheme(name: str = "api_key", location: str = "header") -> dict:
    return {"type": "apiKey", "name": name, "in": location}

def bearer_scheme() -> dict:
    return {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
