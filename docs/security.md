# Security

UltraF ships with security primitives that are wired into the application by
default or through configuration: security headers and request-ID middleware,
a CORS policy with credential safeguards, trusted hosts, request size limits
(`RequestLimitsMiddleware`), opt-in rate limiting (`RateLimitMiddleware`),
CSRF tokens, SSRF guards, secret redaction (including `SecretStr` masking in
JSON responses), password hashing, API keys, sessions, and signed tokens.

```python
from ultraf import Application

app = Application(
    rate_limit_requests=100,
    rate_limit_window_seconds=60,
    max_request_bytes=10 * 1024 * 1024,
    max_header_bytes=64 * 1024,
)
```

Security settings also load from TOML. See [Configuration](configuration.md)
for the `[security]` keys and how each one is enforced.

Start with secure defaults and configure allowed origins and hosts explicitly.
Never log credentials or commit secret values. See
[authentication](authentication.md), [authorization](authorization.md), and
[Studio security](studio-security.md).
