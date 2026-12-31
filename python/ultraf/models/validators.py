"""Reusable validators for model values."""
import re


def not_empty(value):
    if not value:
        raise ValueError("Value must not be empty")
    return value

def min_length(minimum: int):
    def validator(value):
        if len(value) < minimum:
            raise ValueError(f"Must contain at least {minimum} characters")
        return value
    return validator

def email(value: str) -> str:
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", value):
        raise ValueError("Invalid email address")
    return value
