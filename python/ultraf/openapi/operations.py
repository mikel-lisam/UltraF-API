"""OpenAPI operation helpers."""
def operation(summary: str | None = None, description: str | None = None, responses=None) -> dict:
    return {"summary": summary, "description": description, "responses": responses or {"200": {"description": "Successful response"}}}
