import logging

from ultraf.logging import JsonFormatter, redact


def test_redaction():
    assert redact({"password": "secret", "name": "Ada"}) == {"password": "[REDACTED]", "name": "Ada"}

def test_json_formatter():
    record = logging.LogRecord("test", logging.INFO, __file__, 1, "hello", (), None)
    assert "hello" in JsonFormatter().format(record)
