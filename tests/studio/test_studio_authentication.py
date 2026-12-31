from ultraf.studio.authentication import StudioAuthenticator


def test_authenticator():
    auth = StudioAuthenticator({"ada": "password"})
    user = auth.authenticate("ada", "password")
    assert user is not None
    assert auth.verify_token(auth.issue_token(user))["sub"] == "ada"
    assert auth.authenticate("ada", "wrong") is None
