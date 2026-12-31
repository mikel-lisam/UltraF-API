# Studio security

Studio is an administrative interface. Keep authentication enabled, restrict
origins, keep CSRF protection enabled, redact secrets, and disable browser
execution unless it is required.

## Authentication and CSRF

Studio requires a bearer token for every API route when
`authentication_required` is enabled (the default). Sign in through
`POST /studio/auth/token`; the response contains both `access_token` and a
signed `csrf_token`.

State-changing requests (`POST`, `PUT`, `PATCH`, `DELETE`) must send the CSRF
token in the `X-CSRF-Token` header while authentication is enabled. Tokens are
signed with `StudioConfig.secret_key` and bound to the authenticated session,
so change `secret_key` for any non-local deployment.

## Secret redaction

Execution results are redacted before they are stored in Studio history or
returned to the client: sensitive response headers (`authorization`, `cookie`,
`api_key`, and friends) are replaced with `[REDACTED]`, and `SecretStr` values
in response bodies are masked. Do not disable this layer, and review
`access.py`, `origin_policy.py`, `authentication.py`, `authorization.py`, and
the execution policy before exposing Studio to a network.

## Execution policy

Browser execution follows redirects only to allowlisted destinations; the
allowlist is re-checked on every hop. Configure `allowed_hosts` /
`allowed_origins` on `ExecutionPolicy` before enabling browser execution.
