"""Pass extracted values into subsequent requests."""
import re
from typing import cast


def interpolate(value, variables: dict):
    if isinstance(value, str):
        return re.sub(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}", lambda m: str(variables.get(m.group(1), m.group(0))), value)
    if isinstance(value, dict):
        return {key: interpolate(item, variables) for key, item in value.items()}
    if isinstance(value, list):
        return [interpolate(item, variables) for item in value]
    return value

class TestChain:
    def __init__(self, variables: dict | None = None) -> None:
        self.variables = variables if variables is not None else {}

    def prepare(self, request: dict) -> dict:
        return cast("dict", interpolate(request, self.variables))
