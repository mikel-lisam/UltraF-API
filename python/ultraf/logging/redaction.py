"""Recursive sensitive-field redaction."""
SENSITIVE_FIELDS = {"password", "token", "secret", "authorization", "cookie", "api_key", "apikey"}

def redact(value, fields=None):
    fields = {field.lower() for field in (fields or SENSITIVE_FIELDS)}
    if isinstance(value, dict):
        return {key: "[REDACTED]" if str(key).lower() in fields else redact(item, fields) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return type(value)(redact(item, fields) for item in value)
    return value

class RedactingFilter:
    def __init__(self, fields=None) -> None:
        self.fields = fields

    def filter(self, record) -> bool:
        if hasattr(record, "args") and isinstance(record.args, dict):
            record.args = redact(record.args, self.fields)
        return True
