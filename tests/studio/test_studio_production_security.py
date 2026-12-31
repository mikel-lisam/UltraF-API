from ultraf.studio.origin_policy import OriginPolicy
from ultraf.security import SSRFGuard
from ultraf.logging import redact

def test_studio_security_defaults():
    assert not OriginPolicy(["https://studio.example"]).allows("https://evil.example")
    assert not SSRFGuard().validate("http://127.0.0.1/admin")
    assert redact({"authorization": "secret"})["authorization"] == "[REDACTED]"
