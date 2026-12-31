"""Settings validation."""
from .settings import Settings
from ultraf.exceptions import ValidationException

def validate_settings(settings: Settings) -> Settings:
    errors = []
    if not 1 <= settings.port <= 65535:
        errors.append({"loc": ["port"], "msg": "Port must be between 1 and 65535"})
    if settings.workers < 1:
        errors.append({"loc": ["workers"], "msg": "Workers must be positive"})
    if settings.debug and settings.host == "0.0.0.0":
        errors.append({"loc": ["debug"], "msg": "Debug mode should not be exposed on all interfaces"})
    if errors:
        raise ValidationException(errors)
    return settings
