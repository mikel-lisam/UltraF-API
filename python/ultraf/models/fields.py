"""Declarative model fields."""
from dataclasses import dataclass
from typing import Any, Callable

@dataclass
class FieldInfo:
    default: Any = ...
    default_factory: Callable | None = None
    alias: str | None = None
    description: str | None = None
    example: Any = None
    required: bool = False

def Field(default=..., *, default_factory=None, alias=None, description=None, example=None, required=False, **kwargs) -> Any:
    return FieldInfo(default=default, default_factory=default_factory, alias=alias,
                     description=description, example=example, required=required or default is ...)
