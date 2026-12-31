# Configuration

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

UltraF's configuration system manages settings, profiles, environment variables, and secrets. It
lets you define application behavior for different environments (development, testing, production)
and keep sensitive data out of your code.

## Table of Contents

- [Configuration Overview](#configuration-overview)
- [Settings](#settings)
- [Configuration Profiles](#configuration-profiles)
- [Environment Variables](#environment-variables)
- [Configuration Files](#configuration-files)
- [Secrets Management](#secrets-management)
- [Validation](#validation)
- [Loading Configuration](#loading-configuration)

## Configuration Overview

UltraF's configuration is built on four layers:

```
Settings (Python) → Profiles (TOML) → Environment Variables → Secrets
```

Each layer can override the previous one, giving you flexibility from code defaults to environment
overrides:

| Layer | Purpose | Priority |
| --- | --- | --- |
| **Settings** | Default values in Python code | Lowest |
| **Profiles** | Environment-specific TOML files | Medium |
| **Environment variables** | Runtime overrides | High |
| **Secrets** | Sensitive values (not in config files) | Highest |

## Settings

Define application settings as a typed Python object:

```python
from ultraf.configuration.settings import Settings

class Settings(Settings):
    # Application
    title: str = "My API"
    debug: bool = False
    host: str = "127.0.0.1"
    port: int = 8000

    # Security
    secret_key: str = "change-me"
    cors_origins: list[str] = ["http://localhost:3000"]

    # Database
    database_url: str = "sqlite:///app.db"

    # Studio
    studio_enabled: bool = True
    studio_authentication: bool = False
```

Settings are typed and validated on load. Access them anywhere via dependency injection:

```python
from ultraf.dependencies import inject

@app.get("/info")
async def info(settings: Settings = inject()):
    return {"title": settings.title, "debug": settings.debug}
```

## Configuration Profiles

Profiles are TOML configuration files for different environments. UltraF ships with these profiles
in the `configs/` directory:

| Profile | Purpose |
| --- | --- |
| `development.toml` | Local development — debug on, relaxed security |
| `testing.toml` | Test environment — in-memory database, no auth |
| `production.toml` | Production — secure defaults, no debug |
| `deployment.toml` | Deployment-specific settings |
| `security.toml` | Security-specific configuration |
| `logging.toml` | Logging configuration |
| `studio.toml` | Studio configuration |

### Example profile

```toml
# configs/development.toml
[app]
title = "UltraF Dev API"
debug = true
host = "127.0.0.1"
port = 8000

[database]
url = "sqlite:///dev.db"

[studio]
enabled = true
authentication_required = false

[security]
secret_key = "dev-secret-only"
cors_origins = ["http://localhost:3000", "http://localhost:5173"]
```

### Loading a profile

```python
from ultraf.configuration.loader import load_config

config = load_config(profile="development")
# Or load the default profile
config = load_config()
```

### Selecting profiles

Set the active profile via environment variable:

```bash
export ULTRAF_PROFILE=production
```

Or in code:

```python
config = load_config(profile="production")
```

## Environment Variables

Environment variables override profile settings at runtime. UltraF maps environment variables
to settings automatically:

| Environment Variable | Setting |
| --- | --- |
| `ULTRAF_PROFILE` | Active profile name |
| `ULTRAF_DEBUG` | Debug mode |
| `ULTRAF_HOST` | Server host |
| `ULTRAF_PORT` | Server port |
| `ULTRAF_SECRET_KEY` | Secret key |
| `ULTRAF_DATABASE_URL` | Database URL |
| `ULTRAF_STUDIO_ENABLED` | Studio enabled |
| `ULTRAF_STUDIO_AUTH` | Studio authentication required |
| `ULTRAF_CORS_ORIGINS` | CORS origins (comma-separated) |
| `ULTRAF_MAX_REQUEST_BYTES` | Max request body size |

### Using environment variables

```bash
# Set environment variables
export ULTRAF_PROFILE=production
export ULTRAF_HOST=0.0.0.0
export ULTRAF_PORT=8000
export ULTRAF_SECRET_KEY="your-production-secret"
export ULTRAF_DATABASE_URL="postgresql://user:pass@db:5432/mydb"
export ULTRAF_CORS_ORIGINS="https://myapp.com,https://app.myapp.com"
```

```python
# They override profile settings automatically
config = load_config()
# config.host == "0.0.0.0" (from ULTRAF_HOST)
# config.secret_key == "your-production-secret" (from ULTRAF_SECRET_KEY)
```

### List format for arrays

```bash
export ULTRAF_CORS_ORIGINS="https://myapp.com,https://app.myapp.com"
# → cors_origins = ["https://myapp.com", "https://app.myapp.com"]
```

## Configuration Files

Configuration files use TOML format. A complete configuration file:

```toml
# configs/production.toml
[app]
title = "UltraF Production API"
debug = false
host = "0.0.0.0"
port = 8000
workers = 4

[database]
url = "postgresql://user:password@localhost:5432/mydb"
pool_size = 10
max_overflow = 20

[security]
secret_key = "${ULTRAF_SECRET_KEY}"
cors_origins = ["https://myapp.com"]
rate_limit_requests = 100
rate_limit_window_seconds = 60

[studio]
enabled = true
authentication_required = true
max_history = 500
max_response_bytes = 1048576

[logging]
level = "info"
format = "json"
```

### Configuration file discovery

UltraF looks for configuration files in this order:

1. Path specified in `load_config(path=...)`
2. `./configs/{profile}.toml`
3. `./config.toml`
4. Built-in defaults

## Secrets Management

Secrets (passwords, API keys, tokens) should never be stored in configuration files. UltraF's
secrets module provides secure secret management:

### Environment-based secrets

```python
from ultraf.configuration.secrets import Secret

# A secret loaded from an environment variable
db_password = Secret.from_env("DATABASE_PASSWORD")

# Use the secret — it's never logged or serialized
engine = DatabaseEngine(f"postgresql://user:{db_password}@localhost/mydb")
```

### Secret redaction

Secrets are automatically redacted in logs and error responses:

```python
# If a secret appears in a log message, it's replaced with [REDACTED]
logger.info(f"Connecting to DB with password {db_password}")
# → "Connecting to DB with password [REDACTED]"
```

### Encrypted secrets

For secrets that must be stored in files:

```python
from ultraf.configuration.secrets import EncryptedSecret

# Encrypt a secret with a master key
secret = EncryptedSecret("my-api-key", master_key="master-key-here")
secret.save("secrets.enc")

# Load and decrypt
loaded = EncryptedSecret.load("secrets.enc", master_key="master-key-here")
api_key = loaded.value
```

## Validation

Settings are validated on load. Invalid configuration raises a clear error:

```python
from ultraf.configuration.validation import validate_settings

class Settings(Settings):
    port: int = 8000
    cors_origins: list[str] = []

# Validate
validate_settings(Settings())
# Raises ValidationException if any field is invalid
```

### Custom validation

```python
class Settings(Settings):
    port: int = 8000
    cors_origins: list[str] = []

    def validate(self):
        if not (1 <= self.port <= 65535):
            raise ValueError("Port must be between 1 and 65535")
        if self.debug and "production" in self.title.lower():
            raise ValueError("Debug mode cannot be enabled in production")
```

## Loading Configuration

### The loader API

```python
from ultraf.configuration.loader import load_config

# Load with default profile
config = load_config()

# Load a specific profile
config = load_config(profile="production")

# Load from a specific file
config = load_config(path="configs/custom.toml")

# Merge with environment overrides
config = load_config(profile="production", use_env=True)
```

### Configuration in the Application

```python
from ultraf import Application
from ultraf.configuration.loader import load_config

config = load_config(profile="production")

app = Application(
    title=config.title,
    debug=config.debug,
    max_request_bytes=config.max_request_bytes,
)
```

## Summary

- **Settings** are typed Python objects with defaults
- **Profiles** are TOML files for each environment (dev, testing, production)
- **Environment variables** override profiles at runtime
- **Secrets** are loaded from environment variables and auto-redacted in logs
- Configuration is validated on load with clear error messages
- Use `load_config()` to load settings with profile and environment merging

See [Environment Variables](environment-variables.md) for the full variable reference, and [Deployment](deployment.md) for production configuration.
