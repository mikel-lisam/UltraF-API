"""Environment variable operations."""
from typing import cast


def get_variables(environment: dict) -> dict:
    return cast("dict", environment.get("variables", {}))

def set_variable(environment: dict, name: str, value: str) -> dict:
    environment.setdefault("variables", {})[name] = value
    return environment

def delete_variable(environment: dict, name: str) -> dict:
    environment.get("variables", {}).pop(name, None)
    return environment
