from ultraf.security import SSRFGuard


def test_ssrf_guard():
    guard = SSRFGuard()
    assert not guard.validate("http://127.0.0.1/")
    assert not guard.validate("file:///etc/passwd")
    assert guard.validate("https://example.com")
