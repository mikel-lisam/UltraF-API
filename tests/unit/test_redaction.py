from ultraf.logging.redaction import redact


def test_nested_redaction():
    value = redact({"user": {"token": "abc", "name": "Ada"}})
    assert value["user"]["token"] == "[REDACTED]"
    assert value["user"]["name"] == "Ada"
