# Configuration

Settings can come from defaults, TOML profiles, environment variables, and explicit overrides.

```python
from ultraf.configuration import Settings

settings = Settings.from_env(port=9000, debug=True)
```

Profiles live in `configs/development.toml`, `configs/testing.toml`, and `configs/production.toml`. Environment variables use the `ULTRAF_` prefix, for example `ULTRAF_PORT` and `ULTRAF_DATABASE_URL`.

## Security settings

The `[security]` section of a configuration file is applied to the application
when its values are passed to `Application(...)` (for example via
`Settings(**load_settings("configs/production.toml").to_dict())`):

```toml
[security]
allowed_origins = []
trusted_hosts = ["api.example.com"]
secret_key = "change-me-32-chars-or-more"
secure_cookies = true
csrf_enabled = true
rate_limit_requests = 100
rate_limit_window_seconds = 60
max_request_bytes = 10485760
max_header_bytes = 65536
allow_private_networks = false
```

These values are enforced by the framework:

- `max_request_bytes` / `max_header_bytes` are applied by the built-in
  `RequestLimitsMiddleware` (413 for oversized bodies, 431 for oversized
  headers). They also bound the ASGI request body before dispatch.
- `rate_limit_requests` / `rate_limit_window_seconds` enable the built-in
  `RateLimitMiddleware` (429 with a `Retry-After` header) when the value is
  greater than zero. Rate limiting is opt-in and disabled by default.
- `trusted_hosts`, `allowed_origins`, `secure_cookies`, and `csrf_enabled`
  are consumed by the security configuration and production validation.
- `allow_private_networks` configures `SSRFGuard` for outbound URL validation
  in integrations that fetch remote URLs.

`configs/security.toml` is a reference configuration; copy the values you need
into your application's settings.
