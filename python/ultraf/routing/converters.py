"""Path parameter converters."""
import re
import uuid

CONVERTERS = {
    "str": (r"[^/]+", str),
    "int": (r"-?\d+", int),
    "float": (r"-?(?:\d+\.?\d*|\d*\.\d+)", float),
    "path": (r".*", str),
    "uuid": (r"[0-9a-fA-F-]{36}", uuid.UUID),
}

def convert(name: str, value: str, converter: str = "str"):
    pattern, factory = CONVERTERS.get(converter, CONVERTERS["str"])
    if not re.fullmatch(pattern, value):
        raise ValueError(f"Invalid {converter} value for {name}")
    return factory(value)
