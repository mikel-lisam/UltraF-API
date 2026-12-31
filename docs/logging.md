# Logging

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

UltraF provides a structured logging system with configurable formatters, handlers, filters, and
built-in secret redaction. Logs are captured for the Studio's Observatory and can be exported for
debugging.

## Table of Contents

- [Logging Overview](#logging-overview)
- [Getting a Logger](#getting-a-logger)
- [Log Levels](#log-levels)
- [Formatters](#formatters)
- [Handlers](#handlers)
- [Filters](#filters)
- [Secret Redaction](#secret-redaction)
- [Request Logging](#request-logging)
- [Studio Log Export](#studio-log-export)

## Logging Overview

UltraF's logging system is built on Python's `logging` module, with structured formatting and
integration with the Studio:

```
Application → Logger → Handlers → Console / File / Studio
```

The logging pipeline captures framework log records and makes them available in the Studio's
Observatory, where developers can view, filter, and **export** them.

## Getting a Logger

Use the `get_logger` factory to create a logger with a consistent format:

```python
from ultraf.logging.logger import get_logger

logger = get_logger("ultraf.requests")
logger.info("Processing request", extra={"method": "GET", "path": "/users"})
```

### Logger configuration

```python
logger = get_logger(
    name="ultraf.myapp",
    level="INFO",
    json_format=False,  # Use True for structured JSON logging
)
```

### Logging in modules

Each module should use its own logger for clear, filtered output:

```python
# In routing.py
from ultraf.logging.logger import get_logger
logger = get_logger("ultraf.routing")

# In database.py
logger = get_logger("ultraf.database")
```

## Log Levels

| Level | Numeric | When to use |
| --- | --- | --- |
| `DEBUG` | 10 | Detailed information for debugging |
| `INFO` | 20 | General application events |
| `WARNING` | 30 | Unexpected but handled situations |
| `ERROR` | 40 | Errors that need attention |
| `CRITICAL` | 50 | Fatal errors that prevent operation |

```python
logger.debug("Query executed", extra={"sql": sql, "duration_ms": elapsed})
logger.info("Request completed", extra={"method": "GET", "path": "/users", "status": 200})
logger.warning("Rate limit approaching", extra={"client": ip, "remaining": 5})
logger.error("Database connection failed", extra={"url": db_url})
logger.critical("Unable to start server")
```

## Formatters

UltraF provides two formatters:

### Console formatter

Human-readable output for development:

```python
from ultraf.logging.formatter import ConsoleFormatter

handler = logging.StreamHandler()
handler.setFormatter(ConsoleFormatter())
logger.addHandler(handler)
```

Output:
```
INFO     ultraf.requests: Processing request method=GET path=/users
```

### JSON formatter

Structured output for production and log aggregation:

```python
from ultraf.logging.formatter import JsonFormatter

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger.addHandler(handler)
```

Output:
```json
{"timestamp": "2026-12-31T12:00:00Z", "level": "INFO", "logger": "ultraf.requests", "message": "Processing request", "method": "GET", "path": "/users"}
```

### Configuration via profile

```toml
# configs/logging.toml
[logging]
level = "info"
format = "json"  # or "console"
```

## Handlers

Attach handlers to send logs to different destinations:

### Console handler (default)

```python
handler = logging.StreamHandler()
logger.addHandler(handler)
```

### File handler

```python
from ultraf.logging.handlers import RotatingFileHandler

file_handler = RotatingFileHandler(
    "logs/app.log",
    max_bytes=10 * 1024 * 1024,  # 10 MB per file
    backup_count=5,               # Keep 5 rotated files
)
file_handler.setFormatter(JsonFormatter())
logger.addHandler(file_handler)
```

### Multiple handlers

```python
# Console for development, file for production
console_handler = logging.StreamHandler()
console_handler.setFormatter(ConsoleFormatter())

file_handler = RotatingFileHandler("logs/app.log", max_bytes=10 * 1024 * 1024, backup_count=5)
file_handler.setFormatter(JsonFormatter())

logger.addHandler(console_handler)
logger.addHandler(file_handler)
```

## Filters

Filters control which log records are processed:

```python
from ultraf.logging.filters import LevelFilter, KeywordFilter

# Only log WARNING and above to a specific handler
warning_handler = logging.StreamHandler()
warning_handler.addFilter(LevelFilter("WARNING"))
logger.addHandler(warning_handler)

# Filter out specific keywords
filtered_handler = logging.StreamHandler()
filtered_handler.addFilter(KeywordFilter(exclude=["health-check", "ping"]))
logger.addHandler(filtered_handler)
```

## Secret Redaction

UltraF automatically redacts sensitive values in log messages. Common sensitive patterns are
detected and replaced with `[REDACTED]`:

- `authorization` header values
- `cookie` values
- `password` fields
- `token` and `secret` values
- API keys

```python
# The redaction filter is applied automatically
logger.info(f"Auth header: {request.header('authorization')}")
# → "Auth header: [REDACTED]"
```

### Custom redaction

```python
from ultraf.logging.redaction import RedactionFilter, add_sensitive_pattern

# Add a custom pattern to redact
add_sensitive_pattern("credit_card")

redaction_filter = RedactionFilter()
logger.addFilter(redaction_filter)
```

## Request Logging

UltraF logs every request automatically via request logging middleware:

```python
from ultraf.logging.request_logging import log_request

# The framework calls this automatically
# You can also call it manually
await log_request(request, response)
```

Each request log includes:

| Field | Description |
| --- | --- |
| `method` | HTTP method |
| `path` | Request path |
| `status` | Response status code |
| `duration_ms` | Request duration |

### Configuring request logging

```toml
[logging]
request_logging = true
log_request_body = false  # Don't log request bodies (privacy)
log_response_body = false
```

## Studio Log Export

The Studio captures application and server logs and makes them available for viewing and export:

### Viewing logs

Visit the **Observatory** in the Studio (`/studio`) → **Logs** tab to view captured log entries
with filtering.

### Exporting logs

Developers can export server logs in two formats:

- **Export .txt** — plain-text log file
- **Export .json** — structured JSON with format, version, count, and log entries

Via the API:

```
GET /studio/logs/export?format=txt    # Plain text
GET /studio/logs/export?format=json   # Structured JSON
```

Both formats include `content-disposition` attachment headers for direct download. See
[Studio](studio.md#observatory) for the UI workflow.

## Summary

- Use `get_logger(name)` to create consistently formatted loggers
- Choose between **ConsoleFormatter** (human-readable) and **JsonFormatter** (structured)
- Attach multiple handlers (console, rotating file) for different destinations
- Use filters to control which records reach which handlers
- **Secret redaction** is automatic — sensitive values never appear in logs
- Request logging captures method, path, status, and duration automatically
- The Studio captures logs and supports **export in JSON and TXT formats**

See [Configuration](configuration.md#logging-configuration) for logging configuration, and [Studio](studio.md) for the Observatory and log export workflow.
