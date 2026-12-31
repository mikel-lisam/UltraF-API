"""Declarative model fields and validation constraints."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass
class FieldInfo:
    """Metadata attached to a model field.

    Constraints are kept in a dictionary so new validators can be added without
    changing the public ``Field`` signature.
    """

    default: Any = ...
    default_factory: Callable[[], Any] | None = None
    alias: str | None = None
    description: str | None = None
    example: Any = None
    required: bool = False
    constraints: dict[str, Any] = field(default_factory=dict)


def Field(
    default: Any = ...,
    *,
    default_factory: Callable[[], Any] | None = None,
    alias: str | None = None,
    description: str | None = None,
    example: Any = None,
    required: bool = False,
    **constraints: Any,
) -> Any:
    """Declare a model field with optional validation constraints.

    Examples include ``Field(min_length=2)``, ``Field(ge=16, le=100)`` and
    ``Field(pattern=r"^[^@]+@[^@]+$")``.
    """
    if default is not ... and default_factory is not None:
        raise ValueError("Field cannot specify both default and default_factory")
    return FieldInfo(
        default=default,
        default_factory=default_factory,
        alias=alias,
        description=description,
        example=example,
        required=required or default is ... and default_factory is None,
        constraints=dict(constraints),
    )


__all__ = ["Field", "FieldInfo"]
