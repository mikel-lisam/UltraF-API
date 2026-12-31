"""Validation errors with optional field locations."""
from .base import UltraFException


class ValidationException(UltraFException):
    status_code = 422

    def __init__(self, errors: list[dict] | str, **details) -> None:
        self.errors = errors if isinstance(errors, list) else [{"message": errors}]
        super().__init__("Validation failed", errors=self.errors, **details)

ValidationError = ValidationException
