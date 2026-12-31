# Authentication

Use `APIKeyManager`, `SessionStore`, or the self-contained HMAC `JWT` helper for development. Production applications should use a vetted identity provider and secret manager.

```python
from ultraf.security import JWT

tokens = JWT("replace-with-a-secret")
token = tokens.encode({"sub": "user-1"}, expires_in=3600)
```

Validate the token before issuing a response and always check expiration.
