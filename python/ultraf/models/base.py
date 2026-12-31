"""A small declarative, dependency-free model implementation."""
import json
from typing import Any, Dict
from .fields import FieldInfo
from ultraf.exceptions import ValidationException

class BaseModel:
    model_config: "dict[str, object]" = {"extra": "ignore"}

    def __init__(self, **data: Any) -> None:
        annotations: dict[str, object] = {}
        for cls in reversed(type(self).__mro__):
            annotations.update(getattr(cls, "__annotations__", {}))
        errors = []
        values = {}
        for name in annotations:
            if name.startswith("_") or name == "model_config":
                continue
            default = getattr(type(self), name, ...)
            alias = default.alias if isinstance(default, FieldInfo) else None
            key = alias or name
            if key in data:
                value = data[key]
            elif isinstance(default, FieldInfo):
                if default.default_factory is not None:
                    value = default.default_factory()
                elif default.default is not ...:
                    value = default.default
                else:
                    errors.append({"loc": [name], "msg": "Field required", "type": "missing"})
                    continue
            elif default is not ...:
                value = default
            else:
                errors.append({"loc": [name], "msg": "Field required", "type": "missing"})
                continue
            values[name] = value
            setattr(self, name, value)
        if errors:
            raise ValidationException(errors)
        known_keys = set()
        for name in values:
            default = getattr(type(self), name, None)
            known_keys.add(default.alias if isinstance(default, FieldInfo) and default.alias else name)
        extra = set(data) - known_keys
        if extra and self.model_config.get("extra") == "forbid":
            raise ValidationException([{"loc": [key], "msg": "Extra input not permitted", "type": "extra"} for key in extra])

    @classmethod
    def model_validate(cls, value):
        if isinstance(value, cls):
            return value
        if not isinstance(value, dict):
            raise ValidationException("Model input must be an object")
        return cls(**value)

    def model_dump(self, **kwargs) -> Dict[str, Any]:
        result = {}
        for key, value in self.__dict__.items():
            if hasattr(value, "model_dump"):
                value = value.model_dump()
            elif isinstance(value, list):
                value = [item.model_dump() if hasattr(item, "model_dump") else item for item in value]
            result[key] = value
        return result


    def dict(self, **kwargs) -> Dict[str, Any]:
        return self.model_dump(**kwargs)

    def model_dump_json(self, **kwargs) -> str:
        return json.dumps(self.model_dump(), **kwargs)

    def json(self, **kwargs) -> str:
        return self.model_dump_json(**kwargs)

    @classmethod
    def model_json_schema(cls) -> Dict[str, Any]:
        properties = {}
        required: list[str] = []
        for name in getattr(cls, "__annotations__", {}):
            if name.startswith("_") or name == "model_config":
                continue
            default = getattr(cls, name, ...)
            properties[name] = {"title": name.replace("_", " ").title()}
            if not isinstance(default, FieldInfo) or default.default is ...:
                if default is ... or (isinstance(default, FieldInfo) and default.default_factory is None):
                    required.append(name)
        return {"title": cls.__name__, "type": "object", "properties": properties, "required": required}

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.model_dump()!r})"

    def __eq__(self, other) -> bool:
        return type(self) is type(other) and self.model_dump() == other.model_dump()
