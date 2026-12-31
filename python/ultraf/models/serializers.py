import json


def serialize(value):
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if hasattr(value, "dict"):
        return value.dict()
    return value

def dumps(value, **kwargs) -> str:
    return json.dumps(serialize(value), **kwargs)
