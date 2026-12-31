# Environment Variables

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

UltraF reads configuration from environment variables, with sensible defaults for development.
Environment variables are the primary mechanism for configuring deployments without changing code.

## Table of Contents

- [Overview](#overview)
- [Server Variables](#server-variables)
- [Database Variables](#database-variables)
- [Security Variables](#security-variables)
- [Rate Limiting Variables](#rate-limiting-variables)
- [Request Limit Variables](#request-limit-variables)
- [Logging Variables](#logging-variables)
- [Background Task Variables](#background-task-variables)
- [Studio Variables](#studio-variables)
- [Best Practices](#best-practices)

## Overview

Environment variables override configuration file values and are ideal for deployment-specific
settings. They follow the `ULTRAF_` prefix convention.

```bash
export ULTRAF_HOST=0.0.0.0
export ULTRAF_PORT=8000
export ULTRAF_SECRET_KEY="your-secret-key"
```

## Server Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ULTRAF_HOST` | `127.0.0.1` | Bind address for the HTTP server |
| `ULTRAF_PORT` | `8000` | HTTP port to listen on |
| `ULTRAF_DEBUG` | `false` | Enable debug mode (detailed error responses) |
| `ULTRAF_WORKERS` | `1` | Number of worker processes |
| `ULTRAF_RELOAD` | `false` | Enable auto-reload in development |

```bash
# Production server on port 8000, accessible externally
export ULTRAF_HOST=0.0.0.0
export ULTRAF_PORT=8000
export ULTRAF_DEBUG=false
```

## Database Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ULTRAF_DATABASE_URL` | SQLite file | Database connection URL |
| `DATABASE_URL` | — | Alias for `ULTRAF_DATABASE_URL` |

```bash
# PostgreSQL
export ULTRAF_DATABASE_URL="postgresql://user:password@localhost:5432/mydb"

# MySQL
export ULTRAF_DATABASE_URL="mysql://user:password@localhost:3306/mydb"

# SQLite
export ULTRAF_DATABASE_URL="sqlite:///./app.db"
```

## Security Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ULTRAF_SECRET_KEY` | development value | Signing secret for JWT, sessions, CSRF |
| `ULTRAF_CORS_ORIGINS` | — | Comma-separated allowed CORS origins |

```bash
export ULTRAF_SECRET_KEY="a-long-random-secret-string"
export ULTRAF_CORS_ORIGINS="https://app.example.com,https://admin.example.com"
```

## Rate Limiting Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ULTRAF_RATE_LIMIT_REQUESTS` | `0` (disabled) | Max requests per window per client |
| `ULTRAF_RATE_LIMIT_WINDOW_SECONDS` | `60` | Rate-limit window length in seconds |

```bash
export ULTRAF_RATE_LIMIT_REQUESTS=100
export ULTRAF_RATE_LIMIT_WINDOW_SECONDS=60
```

## Request Limit Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ULTRAF_MAX_REQUEST_BYTES` | `10485760` (10 MB) | Maximum request body size |
| `ULTRAF_MAX_HEADER_BYTES` | `65536` (64 KB) | Maximum request header size |

```bash
export ULTRAF_MAX_REQUEST_BYTES=52428800  # 50 MB
export ULTRAF_MAX_HEADER_BYTES=131072     # 128 KB
```

## Logging Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ULTRAF_LOG_LEVEL` | `info` | Minimum log level (debug, info, warning, error, critical) |
| `ULTRAF_LOG_FORMAT` | `console` | Log format (`console` or `json`) |

```bash
export ULTRAF_LOG_LEVEL=debug
export ULTRAF_LOG_FORMAT=json
```

## Background Task Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ULTRAF_QUEUE_URL` | — | Redis URL for the distributed task queue (read by the Go worker) |

```bash
export ULTRAF_QUEUE_URL="redis://localhost:6379/0"
```

> **Note:** `ULTRAF_QUEUE_URL` is read by the Go background worker service
> (`services/ultraf-worker`), not by the Python framework. The Python in-process queue is in-memory
> by default.

## Studio Variables

Studio configuration is managed through the app's settings, but these environment variables
affect Studio behavior:

| Variable | Default | Purpose |
| --- | --- | --- |
| `ULTRAF_STUDIO_ENABLED` | `true` | Enable or disable the Studio interface |
| `ULTRAF_STUDIO_AUTH_REQUIRED` | `true` | Require authentication for Studio API routes |

```bash
export ULTRAF_STUDIO_ENABLED=true
export ULTRAF_STUDIO_AUTH_REQUIRED=true
```

## Best Practices

### Never commit secrets

Never commit real secrets to version control. Use a secret manager in production:

```bash
# Bad — committed to the repo
ULTRAF_SECRET_KEY="real-secret"

# Good — provided by the deployment platform's secret manager
# (e.g., AWS Secrets Manager, Kubernetes secrets, Vault)
```

### Use a `.env` file for development

For local development, use a `.env` file (and add it to `.gitignore`):

```
# .env
ULTRAF_HOST=127.0.0.1
ULTRAF_PORT=8000
ULTRAF_DEBUG=true
ULTRAF_SECRET_KEY=dev-secret-only-for-local
ULTRAF_DATABASE_URL=sqlite:///./dev.db
```

Load it with a tool like `python-dotenv`:

```python
from dotenv import load_dotenv
load_dotenv()
```

### Validate at startup

Validate required environment variables at application startup so misconfiguration fails fast:

```python
import os

required = ["ULTRAF_SECRET_KEY"]
missing = [v for v in required if not os.environ.get(v)]
if missing:
    raise RuntimeError(f"Missing required environment variables: {missing}")
```

### Prefer environment variables for deployment-specific settings

Keep code and configuration files environment-agnostic. Use environment variables to override
deployment-specific values:

| Setting | In code/config | Via env var |
| --- | --- | --- |
| Database URL | `sqlite:///./app.db` (default) | `ULTRAF_DATABASE_URL` |
| Server host | `127.0.0.1` (default) | `ULTRAF_HOST` |
| Secret key | Development value | `ULTRAF_SECRET_KEY` |

## Summary

- UltraF reads configuration from **`ULTRAF_`-prefixed environment variables**
- **Server** variables control host, port, debug, workers, reload
- **Database** variables set the connection URL (`ULTRAF_DATABASE_URL` or `DATABASE_URL`)
- **Security** variables set the signing secret and CORS origins
- **Rate limiting** and **request limits** control throughput and body size
- **Logging** variables control level and format
- **Background task** variables configure the distributed queue (Go worker)
- **Studio** variables control Studio enablement and authentication
- **Never commit secrets** — use a secret manager in production and `.env` for local dev

See [Configuration](configuration.md) for the full configuration system (settings, profiles, config
files), [Deployment](deployment.md) for production deployment, and [Security](security.md) for
security configuration.
