# Authentication

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Authentication verifies the identity of the caller. UltraF provides multiple authentication
mechanisms — JWT, OAuth2, OIDC, API keys, and sessions — each suited to different use cases.

## Table of Contents

- [Authentication Overview](#authentication-overview)
- [JWT Authentication](#jwt-authentication)
- [API Key Authentication](#api-key-authentication)
- [Session Authentication](#session-authentication)
- [OAuth2 and OIDC](#oauth2-and-oidc)
- [Using Authentication in Endpoints](#using-authentication-in-endpoints)
- [User Identity](#user-identity)

## Authentication Overview

| Mechanism | Best For | Complexity |
| --- | --- | --- |
| **JWT** | Stateless APIs, microservices, mobile clients | Low |
| **API Keys** | Server-to-server, machine clients | Low |
| **Sessions** | Browser apps with cookies | Medium |
| **OAuth2** | Third-party integrations, delegated access | High |
| **OIDC** | Single sign-on, federated identity | High |

All mechanisms produce a `User` object that represents the authenticated identity.

## JWT Authentication

JSON Web Tokens are the most common choice for stateless APIs. UltraF provides a complete
JWT implementation with HMAC signing:

```python
from ultraf.security.jwt import create_token, decode_token

# Create a token
token = create_token(
    secret="your-secret-key",
    claims={"user_id": 1, "role": "admin"},
    expires_in=3600,  # 1 hour
)

# Decode and verify a token
payload = decode_token(secret="your-secret-key", token=token)
# → {"user_id": 1, "role": "admin", "exp": 1234567890}
```

### Verifying tokens in middleware

```python
from ultraf.security.jwt import decode_token
from ultraf.responses import JSONResponse

async def jwt_auth_middleware(request, call_next):
    token = (request.header("authorization") or "").removeprefix("Bearer ")
    if not token:
        return JSONResponse({"error": "Authentication required"}, status_code=401)

    try:
        payload = decode_token(secret="your-secret-key", token=token)
        request.state.user = payload
    except Exception:
        return JSONResponse({"error": "Invalid token"}, status_code=401)

    return await call_next(request)

app.middleware.add(jwt_auth_middleware)
```

### JWT claims

| Claim | Description |
| --- | --- |
| `sub` | Subject — the user identifier |
| `exp` | Expiration time (Unix timestamp) |
| `iat` | Issued at (Unix timestamp) |
| `role` | Role or scope |

```python
token = create_token(
    secret="your-secret-key",
    claims={"sub": "user-42", "role": "admin", "iat": 1234567890},
    expires_in=3600,
)
```

## API Key Authentication

API keys are simple and effective for server-to-server communication:

```python
from ultraf.security.api_keys import APIKeyManager

# Initialize the key manager
key_manager = APIKeyManager()

# Register a key
key_manager.register("sk-live-abc123", owner="service-x")

# Verify a key
user = key_manager.verify("sk-live-abc123")
# → {"owner": "service-x", "key": "sk-live-abc123"}
```

### API key middleware

```python
async def api_key_auth_middleware(request, call_next):
    provided = request.header("x-api-key")
    if not provided:
        return JSONResponse({"error": "API key required"}, status_code=401)

    user = key_manager.verify(provided)
    if user is None:
        return JSONResponse({"error": "Invalid API key"}, status_code=401)

    request.state.user = user
    return await call_next(request)

app.middleware.add(api_key_auth_middleware)
```

### Key hashing

For production, store keys as hashes rather than raw values:

```python
# The APIKeyManager hashes keys internally using SHA-256
# Raw keys are never stored — only the hash
key_manager.register("sk-live-abc123", owner="service-x")
# Internally stores: {"sha256:abc123...": {"owner": "service-x"}}
```

## Session Authentication

Sessions are ideal for browser applications using cookies:

```python
from ultraf.security.sessions import SessionStore

# Initialize the session store
sessions = SessionStore()

# Create a session on login
session = sessions.create(user_id=42, data={"role": "admin"})
# → session.id is the session token

# Set the session cookie
response = JSONResponse({"logged_in": True})
response.cookies["session"] = session.id
response.cookies["session"].httponly = True
response.cookies["session"].secure = True

# Retrieve the session on subsequent requests
session = sessions.get(request.cookies.get("session"))
if session:
    request.state.user = session.data
```

### Session store configuration

```python
sessions = SessionStore(
    cookie_name="session",
    max_age=86400,     # 1 day
    path="/",
    secure=True,
    httponly=True,
)
```

## OAuth2 and OIDC

For third-party integrations and federated identity, UltraF provides OAuth2 and OIDC modules.
These are protocol-complete implementations that handle authorization flows, token exchange, and
user information retrieval.

```python
from ultraf.security.oauth2 import OAuth2Provider

oauth = OAuth2Provider(
    client_id="your-client-id",
    client_secret="your-client-secret",
    authorize_url="https://provider.com/authorize",
    token_url="https://provider.com/token",
)

@app.get("/auth/callback")
async def callback(request):
    # Handle the OAuth2 callback and exchange the code for a token
    code = request.query.get("code")
    token = await oauth.exchange_code(code)
    user = await oauth.get_user(token)
    return {"user": user}
```

## Using Authentication in Endpoints

After authentication middleware sets `request.state.user`, access it in your endpoints:

```python
@app.get("/profile")
async def profile(request):
    user = request.state.user
    return {"user_id": user["user_id"], "role": user["role"]}
```

### With dependency injection

```python
from ultraf.dependencies import inject
from ultraf.requests import Request

def get_current_user(request: Request = inject()) -> dict:
    return request.state.user

@app.get("/profile")
async def profile(user: dict = inject(get_current_user)):
    return {"user_id": user["user_id"], "role": user["role"]}
```

## User Identity

The `User` dataclass represents the authenticated identity:

```python
from ultraf.security.authentication import User

@app.get("/me")
async def me(request):
    user = User(
        id=request.state.user["user_id"],
        username=request.state.user.get("username"),
        role=request.state.user.get("role"),
    )
    return user.model_dump()
```

## Summary

- **JWT** for stateless APIs — create and verify tokens with `create_token`/`decode_token`
- **API Keys** for server-to-server — use `APIKeyManager` with built-in hashing
- **Sessions** for browser apps — use `SessionStore` with secure cookies
- **OAuth2/OIDC** for third-party integrations and federated identity
- All mechanisms set `request.state.user` for use in endpoints
- Access the user via `request.state.user` or dependency injection

See [Authorization](authorization.md) for controlling what authenticated users can do, and [Security](security.md) for the full security overview.
