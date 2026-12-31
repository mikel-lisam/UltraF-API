"""Recursive sensitive-field redaction."""
SENSITIVE_FIELDS = {
    "password", "passwd", "token", "secret", "secret_key", "authorization",
    "cookie", "api_key", "apikey", "access_key", "private_key", "session",
    "csrf", "refresh", "signature", "credential", "credentials",
}


def _secret_str_type():
    try:
        from ultraf.security.secrets import SecretStr

        return SecretStr
    except Exception:  # pragma: no cover - security module always available
        return None


def redact(value, fields=None):
    fields = {field.lower() for field in (fields or SENSITIVE_FIELDS)}
    if isinstance(value, dict):
        return {key: "[REDACTED]" if str(key).lower() in fields else redact(item, fields) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return type(value)(redact(item, fields) for item in value)
    secret_type = _secret_str_type()
    if secret_type is not None and isinstance(value, secret_type):
        return "[REDACTED]"
    return value

class RedactingFilter:
    def __init__(self, fields=None) -> None:
        self.fields = fields

    def filter(self, record) -> bool:
        if hasattr(record, "args") and isinstance(record.args, dict):
            record.args = redact(record.args, self.fields)
        return True
