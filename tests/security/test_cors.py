from ultraf.security import CORSPolicy


def test_cors_policy():
    policy = CORSPolicy(allow_origins=["https://example.com"])
    assert policy.allows("https://example.com")
    assert not policy.allows("https://evil.example")
