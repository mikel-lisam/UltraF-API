"""Secret value wrappers that avoid accidental log disclosure."""
import os
from dataclasses import dataclass


@dataclass
class SecretStr:
    value: str
    def __str__(self) -> str:
        return "**********"
    def __repr__(self) -> str:
        return "SecretStr('**********')"
    def get_secret_value(self) -> str:
        return self.value

class SecretManager:
    def get(self, name: str, default: str | None = None) -> SecretStr | None:
        value = os.getenv(name, default)
        return SecretStr(value) if value is not None else None
