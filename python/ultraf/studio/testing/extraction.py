"""Extract values from responses for later test steps."""
from typing import Any

from .assertions import _get_path


def extract(response, path: str, variable: str, variables: dict | None = None) -> dict:
    variables = variables if variables is not None else {}
    try:
        value = response.json()
    except Exception:
        value = response.text
    variables[variable] = _get_path(value, path)
    return variables

class VariableExtractor:
    def __init__(self, variables: dict | None = None) -> None:
        self.variables = variables if variables is not None else {}

    def extract(self, response, path: str, variable: str) -> Any:
        return extract(response, path, variable, self.variables)[variable]
