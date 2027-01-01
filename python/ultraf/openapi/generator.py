"""Generate an OpenAPI document from UltraF route and model metadata."""
from __future__ import annotations

import inspect
import re
import types
from datetime import date, datetime
from typing import Any, Union, cast, get_args, get_origin, get_type_hints
from uuid import UUID

from ultraf.dependencies import Depends
from ultraf.requests import Headers, Request

from .schema import OpenAPISchema


def _is_model(annotation: Any) -> bool:
    return isinstance(annotation, type) and hasattr(annotation, "model_json_schema")


def _annotation_schema(annotation: Any) -> dict:
    if annotation in (inspect.Parameter.empty, Any, object):
        return {}
    origin = get_origin(annotation)
    args = get_args(annotation)
    if origin in (Union, types.UnionType):
        non_none = [item for item in args if item is not type(None)]
        if len(non_none) == 1:
            return _annotation_schema(non_none[0])
        return {"anyOf": [_annotation_schema(item) for item in non_none]}
    if origin in (list, set, frozenset, tuple):
        return {"type": "array", "items": _annotation_schema(args[0] if args else Any)}
    if origin is dict:
        return {"type": "object"}
    if annotation is str:
        return {"type": "string"}
    if annotation is int:
        return {"type": "integer"}
    if annotation is float:
        return {"type": "number"}
    if annotation is bool:
        return {"type": "boolean"}
    if annotation is bytes:
        return {"type": "string", "format": "binary"}
    if annotation is UUID:
        return {"type": "string", "format": "uuid"}
    if annotation is datetime:
        return {"type": "string", "format": "date-time"}
    if annotation is date:
        return {"type": "string", "format": "date"}
    if annotation is type(None):
        return {"type": "null"}
    if _is_model(annotation):
        return {"type": "object"}
    return {"type": "object"}


def _path_param_schema(converter: str) -> dict:
    if converter == "int":
        return {"type": "integer"}
    if converter == "float":
        return {"type": "number"}
    if converter == "uuid":
        return {"type": "string", "format": "uuid"}
    return {"type": "string"}


def _model_schema(model: type, components: dict) -> dict:
    name = model.__name__
    if name not in components:
        schema: dict = cast("dict", getattr(model, "model_json_schema")())  # noqa: B009
        components[name] = schema
    return {"$ref": f"#/components/schemas/{name}"}


class OpenAPIGenerator:
    def __init__(self, app, title: str | None = None, version: str | None = None) -> None:
        self.app = app
        self.title = title or app.title
        self.version = version or app.version

    def generate(self) -> dict:
        info = {"title": self.title, "version": self.version}
        if getattr(self.app, "description", None):
            info["description"] = self.app.description
        schema = OpenAPISchema(info=info)
        schemas: dict[str, Any] = {}
        schema.components["schemas"] = schemas
        for route in self.app.routes:
            if not route.include_in_schema:
                continue
            path = re.sub(
                r"\{([A-Za-z_][A-Za-z0-9_]*)(?::[A-Za-z]+)?\}", r"{\1}", route.path
            )
            operations = schema.paths.setdefault(path, {})
            signature = None
            annotations: dict[str, Any] = {}
            try:
                signature = inspect.signature(route.endpoint)
                annotations = get_type_hints(route.endpoint)
            except (TypeError, ValueError, NameError):
                annotations = getattr(route.endpoint, "__annotations__", {})
            parameters = list(signature.parameters.values()) if signature is not None else []
            for method in sorted(route.methods):
                if method == "HEAD" and "GET" in route.methods:
                    continue
                status_code = str(route.status_code or (201 if method == "POST" else 200))
                operation: dict[str, Any] = {
                    "operationId": f"{route.name}_{method.lower()}",
                    "responses": {
                        status_code: {"description": "Successful response"},
                        "default": {"description": "Error response"},
                    },
                }
                if route.summary:
                    operation["summary"] = route.summary
                if route.description:
                    operation["description"] = route.description
                if route.deprecated:
                    operation["deprecated"] = True
                if route.tags:
                    operation["tags"] = route.tags
                operation_parameters = [
                    {
                        "name": name,
                        "in": "path",
                        "required": True,
                        "schema": _path_param_schema(converter),
                    }
                    for name, converter in route.param_converters.items()
                ]
                request_model = route.request_model
                request_schema = None
                body_required = True
                for parameter in parameters:
                    if parameter.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
                        continue
                    name = parameter.name
                    annotation = annotations.get(name, parameter.annotation)
                    if name in route.param_converters or name in {"request", "req"} or annotation is Request:
                        continue
                    if isinstance(parameter.default, Depends) or name == "headers" or annotation is Headers:
                        continue
                    if name.startswith("header_"):
                        continue
                    if name in {"body", "data", "payload"}:
                        request_schema = _annotation_schema(annotation)
                        if parameter.default is not inspect.Parameter.empty:
                            body_required = False
                        continue
                    if _is_model(annotation):
                        request_model = annotation
                        if parameter.default is not inspect.Parameter.empty:
                            body_required = False
                        continue
                    operation_parameters.append(
                        {
                            "name": name,
                            "in": "query",
                            "required": parameter.default is inspect.Parameter.empty,
                            "schema": _annotation_schema(annotation),
                        }
                    )
                if operation_parameters:
                    operation["parameters"] = operation_parameters
                if request_model is not None:
                    request_schema = _model_schema(request_model, schemas)
                if request_schema is not None:
                    operation["requestBody"] = {
                        "required": body_required,
                        "content": {"application/json": {"schema": request_schema}},
                    }
                response_model = route.response_model
                if response_model is None and signature is not None:
                    return_annotation = annotations.get("return", signature.return_annotation)
                    if _is_model(return_annotation):
                        response_model = return_annotation
                if response_model is not None:
                    operation["responses"][status_code]["content"] = {
                        "application/json": {"schema": _model_schema(response_model, schemas)}
                    }
                operations[method.lower()] = operation
        return schema.to_dict()

    def json(self, **kwargs) -> str:
        import json

        return json.dumps(self.generate(), **kwargs)


__all__ = ["OpenAPIGenerator"]
