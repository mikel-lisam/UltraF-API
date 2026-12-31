"""Settings validation, including production safety checks."""
from __future__ import annotations

from ultraf.exceptions import ValidationException

from .settings import Settings


def validate_settings(settings: Settings) -> Settings:
    errors: list[dict] = []

    def error(field: str, message: str) -> None:
        errors.append({"loc": [field], "msg": message})

    if not 1 <= settings.port <= 65535:
        error("port", "Port must be between 1 and 65535")
    if settings.workers < 1:
        error("workers", "Workers must be positive")
    if not settings.host:
        error("host", "Host must not be empty")
    if settings.debug and settings.host == "0.0.0.0":
        error("debug", "Debug mode should not be exposed on all interfaces")

    if settings.environment.lower() == "production":
        if settings.debug:
            error("debug", "Debug mode must be disabled in production")
        if not settings.trusted_hosts:
            error("trusted_hosts", "Production requires at least one trusted host")
        if (
            not settings.secret_key
            or settings.secret_key == "development-only-change-me"
            or len(settings.secret_key) < 32
        ):
            error("secret_key", "Production requires a secret key of at least 32 characters")
        if not settings.secure_cookies:
            error("secure_cookies", "Secure cookies must be enabled in production")

    if errors:
        raise ValidationException(errors)
    return settings


__all__ = ["validate_settings"]
