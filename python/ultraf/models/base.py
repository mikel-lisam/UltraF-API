"""Declarative models with dependency-free type and constraint validation."""
from __future__ import annotations

import builtins
import re
import types
from datetime import date, datetime
from enum import Enum
from typing import Any, ClassVar, Literal, Union, get_args, get_origin, get_type_hints
from uuid import UUID

from ultraf.exceptions import ValidationException
from ultraf.serialization import json_dumps, to_jsonable

from .fields import FieldInfo


def _model_annotations(model: type) -> dict[str, Any]:
    try:
        return get_type_hints(model, include_extras=True)
    except Exception:
        annotations: dict[str, Any] = {}
        for cls in reversed(model.__mro__):
            annotations.update(getattr(cls, "__annotations__", {}))
        return annotations


def _error(location: list[Any], message: str, kind: str = "value_error") -> dict[str, Any]:
    return {"loc": location, "msg": message, "type": kind}


def _apply_constraints(value: Any, constraints: dict[str, Any], location: list[Any]) -> None:
    for key in ("min_length", "min_items"):
        if key in constraints and hasattr(value, "__len__") and len(value) < constraints[key]:
            raise ValueError(f"Must contain at least {constraints[key]} items")
    for key in ("max_length", "max_items"):
        if key in constraints and hasattr(value, "__len__") and len(value) > constraints[key]:
            raise ValueError(f"Must contain at most {constraints[key]} items")
    comparisons = (("ge", ">="), ("le", "<="), ("gt", ">"), ("lt", "<"))
    for key, operator in comparisons:
        if key not in constraints:
            continue
        expected = constraints[key]
        try:
            passed = {
                ">=": value >= expected,
                "<=": value <= expected,
                ">": value > expected,
                "<": value < expected,
            }[operator]
        except TypeError as exc:
            raise ValueError(f"Cannot apply {key} constraint") from exc
        if not passed:
            raise ValueError(f"Must be {operator} {expected}")
    if "multiple_of" in constraints:
        try:
            if constraints["multiple_of"] == 0:
                raise ValueError("multiple_of cannot be zero")
            if value % constraints["multiple_of"] != 0:
                raise ValueError(f"Must be a multiple of {constraints['multiple_of']}")
        except TypeError as exc:
            raise ValueError("Cannot apply multiple_of constraint") from exc
    pattern = constraints.get("pattern", constraints.get("regex"))
    if pattern is not None:
        try:
            matched = re.search(pattern, str(value))
        except re.error as exc:
            raise ValueError(f"Invalid pattern: {exc}") from exc
        if not matched:
            raise ValueError(f"Does not match pattern {pattern}")
    if "enum" in constraints and value not in constraints["enum"]:
        raise ValueError(f"Must be one of {constraints['enum']}")
    validator = constraints.get("validator")
    if validator is not None:
        try:
            result = validator(value)
        except Exception as exc:
            raise ValueError(str(exc)) from exc
        if result is False:
            raise ValueError("Custom validation failed")


def _coerce(value: Any, annotation: Any, constraints: dict[str, Any], location: list[Any]) -> Any:
    if annotation in (Any, object) or annotation is None:
        _apply_constraints(value, constraints, location)
        return value
    origin = get_origin(annotation)
    args = get_args(annotation)
    if origin in (Union, types.UnionType):
        if value is None and type(None) in args:
            return None
        failures = []
        for option in args:
            if option is type(None):
                continue
            try:
                return _coerce(value, option, constraints, location)
            except (TypeError, ValueError) as exc:
                failures.append(str(exc))
        raise ValueError("; ".join(failures) or "Invalid value")
    if origin is Literal:
        if value not in args:
            raise ValueError(f"Expected one of {args}")
        return value
    if origin in (list, set, frozenset, tuple):
        if not isinstance(value, (list, tuple, set, frozenset)):
            raise ValueError("Expected a list")
        item_type = args[0] if args else Any
        if origin is tuple and len(args) == 2 and args[1] is Ellipsis:
            item_type = args[0]
        converted = []
        for index, item in enumerate(value):
            item_annotation = item_type
            if origin is tuple and args and len(args) > 1 and args[-1] is not Ellipsis:
                item_annotation = args[min(index, len(args) - 1)]
            converted.append(_coerce(item, item_annotation, {}, location + [index]))
        if origin is list:
            result: Any = converted
        elif origin is set:
            result = set(converted)
        elif origin is frozenset:
            result = frozenset(converted)
        else:
            result = tuple(converted)
        _apply_constraints(result, constraints, location)
        return result
    if origin is dict:
        if not isinstance(value, dict):
            raise ValueError("Expected an object")
        key_type, value_type = args if len(args) == 2 else (Any, Any)
        result_dict = {
            _coerce(key, key_type, {}, location + [key]): _coerce(item, value_type, {}, location + [key])
            for key, item in value.items()
        }
        _apply_constraints(result_dict, constraints, location)
        return result_dict
    result_value: Any
    if annotation is str:
        if not isinstance(value, str):
            raise ValueError("Expected a string")
        result_value = value
    elif annotation is bool:
        if isinstance(value, bool):
            result_value = value
        elif isinstance(value, str) and value.lower() in {"true", "false", "1", "0", "yes", "no"}:
            result_value = value.lower() in {"true", "1", "yes"}
        elif value in (0, 1):
            result_value = bool(value)
        else:
            raise ValueError("Expected a boolean")
    elif annotation is int:
        if isinstance(value, bool):
            raise ValueError("Expected an integer")
        try:
            result_value = int(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("Expected an integer") from exc
        if isinstance(value, float) and not value.is_integer():
            raise ValueError("Expected an integer")
    elif annotation is float:
        if isinstance(value, bool):
            raise ValueError("Expected a number")
        try:
            result_value = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("Expected a number") from exc
    elif annotation is bytes:
        if isinstance(value, bytes):
            result_value = value
        elif isinstance(value, str):
            result_value = value.encode()
        else:
            raise ValueError("Expected bytes")
    elif annotation is datetime:
        if isinstance(value, datetime):
            result_value = value
        elif isinstance(value, str):
            try:
                result_value = datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError as exc:
                raise ValueError("Expected an ISO datetime") from exc
        else:
            raise ValueError("Expected an ISO datetime")
    elif annotation is date:
        if isinstance(value, date):
            result_value = value
        elif isinstance(value, str):
            try:
                result_value = date.fromisoformat(value)
            except ValueError as exc:
                raise ValueError("Expected an ISO date") from exc
        else:
            raise ValueError("Expected an ISO date")
    elif annotation is UUID:
        try:
            result_value = value if isinstance(value, UUID) else UUID(str(value))
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError("Expected a UUID") from exc
    elif isinstance(annotation, type) and issubclass(annotation, Enum):
        try:
            result_value = value if isinstance(value, annotation) else annotation(value)
        except ValueError as exc:
            raise ValueError(f"Expected one of {[item.value for item in annotation]}") from exc
    elif isinstance(annotation, type) and issubclass(annotation, BaseModel):
        if isinstance(value, annotation):
            result_value = value
        elif isinstance(value, dict):
            result_value = annotation.model_validate(value)
        else:
            raise ValueError(f"Expected an object for {annotation.__name__}")
    elif annotation in (list, tuple, set, frozenset):
        if not isinstance(value, (list, tuple, set, frozenset)):
            raise ValueError("Expected a list")
        result_value = annotation(value)
    elif annotation is dict:
        if not isinstance(value, dict):
            raise ValueError("Expected an object")
        result_value = value
    elif isinstance(annotation, type):
        if not isinstance(value, annotation):
            raise ValueError(f"Expected {annotation.__name__}")
        result_value = value
    else:
        result_value = value
    _apply_constraints(result_value, constraints, location)
    return result_value


def _dump_value(value: Any) -> Any:
    # Delegate recursively so nested models, dates, UUIDs, bytes, and containers
    # all follow the same JSON-compatible contract.  Unsupported objects must
    # raise rather than leaking into a response as an unserializable value.
    return to_jsonable(value)


def _schema_type(annotation: Any) -> str:
    origin = get_origin(annotation)
    if origin in (list, set, frozenset, tuple):
        return "array"
    if origin is dict:
        return "object"
    if origin in (Union, types.UnionType):
        return "object"
    return {
        str: "string",
        int: "integer",
        float: "number",
        bool: "boolean",
        bytes: "string",
        datetime: "string",
        date: "string",
        UUID: "string",
        dict: "object",
        list: "array",
    }.get(annotation, "object")


class BaseModel:
    """A small declarative model implementation.

    The public API intentionally mirrors the commonly used parts of Pydantic
    without making Pydantic a mandatory dependency.
    """

    model_config: builtins.dict[str, Any] = {"extra": "ignore"}

    def __init__(self, **data: Any) -> None:
        annotations = _model_annotations(type(self))
        errors: list[dict[str, Any]] = []
        known_keys: set[str] = set()
        for name, annotation in annotations.items():
            if name.startswith("_") or name == "model_config" or get_origin(annotation) is ClassVar:
                continue
            default = getattr(type(self), name, ...)
            field_info = default if isinstance(default, FieldInfo) else None
            alias = field_info.alias if field_info else None
            key = alias or name
            known_keys.update({name, key})
            if key in data:
                value = data[key]
            elif field_info is not None and field_info.default_factory is not None:
                value = field_info.default_factory()
            elif field_info is not None and field_info.default is not ...:
                value = field_info.default
            elif field_info is None and default is not ...:
                value = default
            else:
                errors.append(_error([name], "Field required", "missing"))
                continue
            constraints = dict(field_info.constraints) if field_info else {}
            try:
                value = _coerce(value, annotation, constraints, [name])
            except (TypeError, ValueError) as exc:
                errors.append(_error([name], str(exc)))
                continue
            setattr(self, name, value)
        extra = set(data) - known_keys
        if extra and self.model_config.get("extra") == "forbid":
            errors.extend(_error([key], "Extra input not permitted", "extra") for key in sorted(extra))
        elif extra and self.model_config.get("extra") == "allow":
            for key in extra:
                setattr(self, key, data[key])
        if errors:
            raise ValidationException(errors)

    @classmethod
    def model_validate(cls, value: Any) -> BaseModel:
        if isinstance(value, cls):
            return value
        if not isinstance(value, dict):
            raise ValidationException([_error([], "Model input must be an object", "model_type")])
        return cls(**value)

    def model_dump(self, **kwargs: Any) -> builtins.dict[str, Any]:
        return {
            key: _dump_value(value)
            for key, value in self.__dict__.items()
            if not key.startswith("_")
        }

    def dict(self, **kwargs: Any) -> builtins.dict[str, Any]:
        return self.model_dump(**kwargs)

    def model_dump_json(self, **kwargs: Any) -> str:
        return json_dumps(self.model_dump(), **kwargs)

    def json(self, **kwargs: Any) -> str:
        return self.model_dump_json(**kwargs)

    @classmethod
    def model_json_schema(cls) -> builtins.dict[str, Any]:
        properties: dict[str, Any] = {}
        required: list[str] = []
        for name, annotation in _model_annotations(cls).items():
            if name.startswith("_") or name == "model_config" or get_origin(annotation) is ClassVar:
                continue
            default = getattr(cls, name, ...)
            field_info = default if isinstance(default, FieldInfo) else None
            prop: dict[str, Any] = {
                "title": name.replace("_", " ").title(),
                "type": _schema_type(annotation),
            }
            if field_info:
                if field_info.description:
                    prop["description"] = field_info.description
                if field_info.example is not None:
                    prop["example"] = _dump_value(field_info.example)
                # Only JSON-schema-safe constraints belong in the document;
                # callables such as ``validator`` are execution-time only and
                # would make the OpenAPI document unserializable.
                prop.update(
                    {
                        key: value
                        for key, value in field_info.constraints.items()
                        if not callable(value)
                    }
                )
                if field_info.default is not ... and field_info.default_factory is None:
                    prop["default"] = _dump_value(field_info.default)
                if field_info.default is ... and field_info.default_factory is None:
                    required.append(name)
            elif default is ...:
                required.append(name)
            properties[name] = prop
        return {"title": cls.__name__, "type": "object", "properties": properties, "required": required}

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.model_dump()!r})"

    def __eq__(self, other: Any) -> bool:
        return type(self) is type(other) and self.model_dump() == other.model_dump()


Model = BaseModel

__all__ = ["BaseModel", "Model"]
