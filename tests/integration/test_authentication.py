from ultraf.security import JWT, hash_password, verify_password


def test_token_and_password():
    tokens = JWT("secret")
    token = tokens.encode({"sub": "ada"}, expires_in=60)
    assert tokens.decode(token)["sub"] == "ada"
    assert verify_password("pw", hash_password("pw"))
