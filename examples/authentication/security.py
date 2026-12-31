"""Password and token helpers for the authentication example."""
from ultraf.security import hash_password, verify_password, JWT

SECRET = "example-only-secret-change-in-production"
tokens = JWT(SECRET)
passwords = {"ada": hash_password("correct horse battery staple")}

def check_password(username: str, password: str) -> bool:
    encoded = passwords.get(username)
    return bool(encoded and verify_password(password, encoded))

def issue_token(username: str) -> str:
    return tokens.encode({"sub": username}, expires_in=3600)

def current_user(token: str) -> str | None:
    try:
        return tokens.decode(token).get("sub")
    except ValueError:
        return None
