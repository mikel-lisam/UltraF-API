"""Compatibility aliases for model APIs."""
from .base import BaseModel

Model = BaseModel
parse_obj = BaseModel.model_validate
