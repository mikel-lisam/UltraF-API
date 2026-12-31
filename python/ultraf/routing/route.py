"""Compiled route representation."""
import re
from typing import Callable
from .converters import CONVERTERS, convert

class Route:
    def __init__(self, path: str, endpoint: Callable, methods=None, name: str | None = None,
                 include_in_schema: bool = True) -> None:
        self.path = path if path.startswith("/") else "/" + path
        self.endpoint = endpoint
        self.methods = {m.upper() for m in (methods or ["GET"])}
        self.name = name or getattr(endpoint, "__name__", "route")
        self.include_in_schema = include_in_schema
        self.param_converters = {}
        pattern = ""
        cursor = 0
        for match in re.finditer(r"\{([A-Za-z_][A-Za-z0-9_]*)(?::([A-Za-z]+))?\}", self.path):
            pattern += re.escape(self.path[cursor:match.start()])
            param, converter = match.group(1), match.group(2) or "str"
            regex, _ = CONVERTERS.get(converter, CONVERTERS["str"])
            pattern += f"(?P<{param}>{regex})"
            self.param_converters[param] = converter
            cursor = match.end()
        pattern += re.escape(self.path[cursor:])
        self.regex = re.compile("^" + pattern + "$")

    def matches(self, method: str, path: str):
        if method.upper() not in self.methods and not (method.upper() == "HEAD" and "GET" in self.methods):
            return None
        match = self.regex.match(path)
        if not match:
            return None
        values = {}
        for key, value in match.groupdict().items():
            try:
                values[key] = convert(key, value, self.param_converters[key])
            except ValueError:
                return None
        return values

    def url_path_for(self, **params) -> str:
        path = self.path
        for key, value in params.items():
            path = re.sub(rf"\{{{key}(?::[A-Za-z]+)?\}}", str(value), path)
        return path

    def __repr__(self) -> str:
        return f"Route(path={self.path!r}, methods={sorted(self.methods)!r}, name={self.name!r})"
