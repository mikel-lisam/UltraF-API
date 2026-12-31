from ultraf.security import CSRFManager


def test_csrf_round_trip():
    manager = CSRFManager("secret")
    token = manager.generate("session")
    assert manager.validate("session", token)
    assert not manager.validate("other", token)
