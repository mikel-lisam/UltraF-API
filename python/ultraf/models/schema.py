from .base import BaseModel


def model_schema(model) -> dict:
    return model.model_json_schema() if hasattr(model, "model_json_schema") else {"type": "object"}

__all__ = ["BaseModel", "model_schema"]
