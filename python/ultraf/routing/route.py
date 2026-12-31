"""Compiled route representation and route metadata."""
from __future__ import annotations

import re
from collections.abc import Callable
from typing import get_type_hints
from urllib.parse import unquote

from .converters import CONVERTERS, convert


class Route:
    def __init__(
        self,
        path: str,
        endpoint: Callable,
        methods=None,
        name: str | None = None,
        include_in_schema: bool = True,
        status_code: int | None = None,
        **metadata,
    ) -> None:
        self.path = path if path.startswith("/") else "/" + path
        self.endpoint = endpoint
        if methods is None:
            methods = ["GET"]
        elif isinstance(methods, str):
            methods = [methods]
        self.methods = {str(method).upper() for method in methods}
        self.name = name or getattr(endpoint, "__name__", "route")
        self.include_in_schema = include_in_schema
        self.status_code = status_code
        self.metadata = dict(metadata)
        self.tags = list(metadata.get("tags") or [])
        self.summary = metadata.get("summary")
        self.description = metadata.get("description")
        self.deprecated = bool(metadata.get("deprecated", False))
        self.version = metadata.get("version")
        self.request_model = metadata.get("request_model")
        self.response_model = metadata.get("response_model")
        self.dependencies = list(metadata.get("dependencies") or [])
        self.middleware = list(metadata.get("middleware") or [])
        self.param_converters: dict[str, str] = {}
        try:
            annotations = get_type_hints(endpoint)
        except Exception:
            annotations = getattr(endpoint, "__annotations__", {})
        pattern = ""
        cursor = 0
        for match in re.finditer(r"\{([A-Za-z_][A-Za-z0-9_]*)(?::([A-Za-z]+))?\}", self.path):
            pattern += re.escape(self.path[cursor:match.start()])
            param, converter = match.group(1), match.group(2)
            if converter is None:
                annotation = annotations.get(param)
                if annotation is int:
                    converter = "int"
                elif annotation is float:
                    converter = "float"
                else:
                    converter = "str"
                if annotation is not None and getattr(annotation, "__name__", "") == "UUID":
                    converter = "uuid"
            regex, _ = CONVERTERS.get(converter, CONVERTERS["str"])
            pattern += f"(?P<{param}>{regex})"
            self.param_converters[param] = converter
            cursor = match.end()
        pattern += re.escape(self.path[cursor:])
        self.regex = re.compile("^" + pattern + "$")

    def matches(self, method: str, path: str):
        method = method.upper()
        if method not in self.methods and not (method == "HEAD" and "GET" in self.methods):
            return None
        match = self.regex.match(path)
        if not match:
            return None
        values = {}
        for key, value in match.groupdict().items():
            try:
                values[key] = convert(key, unquote(value), self.param_converters[key])
            except (ValueError, TypeError):
                return None
        return values

    def url_path_for(self, **params) -> str:
        path = self.path
        for key, value in params.items():
            path = re.sub(rf"\{{{key}(?::[A-Za-z]+)?\}}", str(value), path)
        return path

    def to_dict(self) -> dict:
        """Return Studio/OpenAPI-safe route metadata."""
        return {
            "path": self.path,
            "methods": sorted(self.methods),
            "name": self.name,
            "tags": self.tags,
            "summary": self.summary,
            "description": self.description,
            "deprecated": self.deprecated,
            "version": self.version,
            "status_code": self.status_code,
            "parameters": dict(self.param_converters),
            "include_in_schema": self.include_in_schema,
        }

    def __repr__(self) -> str:
        return f"Route(path={self.path!r}, methods={sorted(self.methods)!r}, name={self.name!r})"


__all__ = ["Route"]
