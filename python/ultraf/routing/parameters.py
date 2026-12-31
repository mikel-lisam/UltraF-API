"""Path and query parameter declarations."""
from dataclasses import dataclass
from typing import Any


@dataclass
class Parameter:
    name: str
    default: Any = None
    required: bool = False
    description: str | None = None
    example: Any = None

def Path(default=None, **kwargs) -> Parameter:
    return Parameter(kwargs.pop("name", ""), default=default, required=True, **kwargs)

def Query(default=None, **kwargs) -> Parameter:
    return Parameter(kwargs.pop("name", ""), default=default, required=kwargs.pop("required", False), **kwargs)
