from ultraf.logging import redact
from ultraf.security import SecretStr


def test_secret_redaction():
    assert str(SecretStr("secret")) == "**********"
    assert redact({"token": "secret"})["token"] == "[REDACTED]"
