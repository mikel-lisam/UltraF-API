# Security

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Security is a core design principle in UltraF. The framework provides a comprehensive set of
security primitives — authentication, authorization, CSRF, CORS, rate limiting, SSRF protection,
and secret redaction — so you can build safe applications without assembling them from scratch.

## Table of Contents

- [Security Overview](#security-overview)
- [Authentication](#authentication)
- [Authorization](#authorization)
- [CSRF Protection](#csrf-protection)
- [CORS](#cors)
- [Rate Limiting](#rate-limiting)
- [Request Limits](#request-limits)
- [Secret Redaction](#secret-redaction)
- [SSRF Protection](#ssrf-protection)
- [Trusted Proxies](#trusted-proxies)
- [Trusted Hosts](#trusted-hosts)
- [Security Headers](#security-headers)
- [Path Traversal Prevention](#path-traversal-prevention)

## Security Overview

UltraF's security model is **defense in depth** — multiple layers protect your application,
from the middleware pipeline down to individual request handling.

| Layer | Mechanism | Built-in Default |
| --- | --- | --- |
| Middleware | Rate limiting, request limits, security headers, error boundary | Request limits always on |
| Authentication | JWT, OAuth2, OIDC, API keys, sessions | Configure per app |
| Authorization | Permission-based access control | Configure per app |
| CSRF | Signed, session-bound double-submit tokens | Configurable |
| CORS | Origin allowlisting | Configurable |
| Secrets | Automatic redaction in logs and execution results | Always on |
| SSRF | Host allowlisting for server-side requests | Configurable |

## Authentication

Authentication verifies who the caller is. UltraF provides several mechanisms:

- **JWT** — JSON Web Tokens with HMAC signing
- **OAuth2** — OAuth2 flows with token introspection
- **OIDC** — OpenID Connect provider integration
- **API Keys** — Simple key-based authentication
- **Sessions** — Cookie-based session management

See [Authentication](authentication.md) for the complete guide.

## Authorization

Authorization determines what an authenticated user can do. UltraF uses a permission-based model:

```python
from ultraf.security.permissions import Permission, require_permission

# Define permissions
PERMISSION_WRITE = "write:users"
PERMISSION_DELETE = "delete:users"

# Protect an endpoint
@app.delete("/users/{user_id}", dependencies=[require_permission(PERMISSION_DELETE)])
async def delete_user(user_id: int):
    return {"deleted": user_id}
```

Permissions are checked after authentication. See [Authorization](authorization.md) for the full guide.

## CSRF Protection

CSRF (Cross-Site Request Forgery) protection uses signed, session-bound double-submit tokens.
The token is generated on authentication and must be included in state-changing requests:

```python
from ultraf.security.csrf import CSRFManager

csrf = CSRFManager(secret_key="your-secret")

# On login, generate a token
token = csrf.generate(user.id)

# On state-changing requests, validate the token
@app.post("/transfer")
async def transfer(request, call_next):
    provided = request.header("x-csrf-token")
    session_id = request.state.studio_user["sub"]
    if not csrf.validate(session_id, provided):
        return JSONResponse({"error": "Invalid CSRF token"}, status_code=403)
    return await call_next(request)
```

The token is bound to the session ID and signed with the secret key, making it impossible to
forge. Enable CSRF protection via the Studio configuration or manually in your middleware.

## CORS

Cross-Origin Resource Sharing controls which web origins can access your API:

```python
from ultraf.middleware.cors import CORSMiddleware

app.middleware.add(CORSMiddleware(
    allow_origins=["https://myapp.com"],     # Allowed origins
    allow_methods=["GET", "POST", "PUT", "DELETE"],  # Allowed methods
    allow_headers=["authorization", "content-type"], # Allowed headers
    allow_credentials=True,                  # Allow cookies
    allow_origin_regex=r"https://.*\.myapp\.com",  # Or a regex
    max_age=600,                             # Preflight cache duration
))
```

| Parameter | Description |
| --- | --- |
| `allow_origins` | List of allowed origin URLs |
| `allow_origin_regex` | Regex pattern for matching origins |
| `allow_methods` | HTTP methods permitted |
| `allow_headers` | Header names permitted |
| `allow_credentials` | Whether to allow cookies/credentials |
| `max_age` | Preflight request cache duration in seconds |

## Rate Limiting

Rate limiting prevents abuse by restricting how many requests a client can make:

```python
from ultraf.middleware.limits import RateLimitMiddleware

app.middleware.add(RateLimitMiddleware(
    max_requests=100,        # Max requests
    window_seconds=60,       # Per time window
))
```

### Per-route rate limiting

```python
@app.get("/search", dependencies=[rate_limit(max_requests=10, window_seconds=60)])
async def search():
    return {"results": []}
```

### Custom rate limiting

```python
from ultraf.security.rate_limiting import RateLimiter

limiter = RateLimiter(max_requests=100, window_seconds=60)

@app.get("/api")
async def api(request):
    client = request.header("x-forwarded-for") or request.client_host
    if not limiter.allow(client):
        return JSONResponse({"error": "Rate limit exceeded"}, status_code=429)
    return {"ok": True}
```

## Request Limits

UltraF enforces request size limits by default to prevent memory exhaustion:

```python
# Defaults are applied automatically
max_request_bytes = 10 * 1024 * 1024    # 10 MB body
max_header_bytes = 64 * 1024           # 64 KB headers
```

Configure at application creation:

```python
app = Application(max_request_bytes=5 * 1024 * 1024, max_header_bytes=32 * 1024)
```

## Secret Redaction

UltraF automatically redacts sensitive values in logs and execution results. Common sensitive
header names and patterns are detected and replaced with `[REDACTED]`:

- `authorization`
- `cookie`
- `x-api-key`
- `password`
- `token`
- `secret`

This ensures secrets never leak into logs, the Studio history, or error responses.

```python
from ultraf.studio.execution.redaction import redact_execution_result

result = redact_execution_result(raw_result)
# Sensitive headers in result.headers are replaced with "[REDACTED]"
```

## SSRF Protection

Server-Side Request Forgery protection validates URLs before making outbound requests. Use the
`SSRFGuard` primitive to enforce an allowlist and block private/reserved addresses:

```python
from ultraf.security import SSRFGuard

guard = SSRFGuard(allow_private=False, allowed_hosts=["api.example.com", "internal.service"])

# Returns True if the URL is safe to fetch, False otherwise.
if guard.validate("https://api.example.com/data"):
    # safe to make the outbound request
    pass

# raises HTTPException(400) if the URL is unsafe
guard.require("https://api.example.com/data")
```

`SSRFGuard` blocks:
- Non-http(s) schemes
- URLs with embedded credentials
- Hostnames resolving to private, loopback, link-local, multicast, or reserved ranges
- Hostnames not on the allowlist (when `allowed_hosts` is set)

For the Studio's browser execution mode, the same policy applies to redirect targets — only
same-host or allowlisted redirects are permitted.

## Trusted Proxies

When UltraF runs behind a reverse proxy (nginx, a load balancer, a cloud platform), the proxy
appends `X-Forwarded-Proto` and `X-Forwarded-For` headers. UltraF only trusts these headers when
the direct peer is a configured trusted proxy. By default, **no peers are trusted**, so forwarded
headers are ignored unless you explicitly configure them:

```python
app = Application(
    trusted_proxies=["10.0.0.2", "172.16.0.0/12"],  # proxy IPs/CIDRs
)
```

- Pass `"*"` to trust every peer (useful for local development, never for production).
- When trusted, `request.scheme` reflects the original client scheme (`http` vs `https`).
- When untrusted, `X-Forwarded-*` headers are ignored, preventing header spoofing.

## Trusted Hosts

Validate the `Host` header against an allowlist to prevent host header injection:

```python
from ultraf.security import TrustedHosts

hosts = TrustedHosts(hosts=["api.example.com", "www.example.com"])
hosts.validate(request.host)  # raises HTTPException(400) if invalid
```

## Security Headers

Add security headers automatically to every response:

```python
from ultraf.middleware.security_headers import SecurityHeadersMiddleware

app.middleware.add(SecurityHeadersMiddleware())
```

This adds:

| Header | Purpose |
| --- | --- |
| `X-Content-Type-Options` | Prevent MIME-type sniffing |
| `X-Frame-Options` | Prevent clickjacking |
| `Strict-Transport-Security` | Enforce HTTPS |
| `Referrer-Policy` | Control referrer information |
| `X-XSS-Protection` | XSS protection |

## Path Traversal Prevention

Route-level input sanitization prevents path traversal attacks. The `path` converter and file
serving mechanisms validate and sanitize inputs:

```python
# The path converter sanitizes multi-segment paths
@app.get("/files/{file_path:path}")
async def get_file(file_path: str):
    # file_path is validated — cannot escape the base directory
    return FileResponse(f"/var/files/{file_path}")
```

## Summary

- Authentication and authorization are configurable per application
- CSRF protection uses signed, session-bound tokens
- CORS is controlled via origin allowlisting
- Rate limiting and request limits are built-in and configurable
- Secret redaction is always on — sensitive values never appear in logs
- SSRF protection validates outbound request targets
- Security headers are added via middleware
- Path traversal is prevented at the routing layer

See [Authentication](authentication.md) and [Authorization](authorization.md) for deep dives.
