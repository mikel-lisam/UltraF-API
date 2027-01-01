# Getting Started

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="280" />
</p>

<p align="center">
  <em><strong>Maximum capability. Minimum complexity. Engineered without compromise.</strong></em>
</p>

Welcome to **UltraF** — a typed Python web framework with a native Rust runtime, a C ABI, a Go
background worker, and the bundled **UltraF Studio** API engineering platform. This guide takes
you from zero to a running application, and points you to the deeper guides for every feature.

> [!IMPORTANT]
> **Beta testing mode.** UltraF is currently in **beta**. The API is feature-complete and stable
> for day-to-day use, but may undergo breaking changes as the framework matures toward a stable
> release.

## Table of Contents

- [What is UltraF?](#what-is-ultraF)
- [Architecture Overview](#architecture-overview)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Your First Application](#your-first-application)
- [Running the Server](#running-the-server)
- [The UltraF Studio](#the-ultraF-studio)
- [Project Structure](#project-structure)
- [Next Steps](#next-steps)

## What is UltraF?

UltraF is a **Python-first backend framework** that gives you a coherent, batteries-included
toolkit for building production HTTP services. It covers routing, validation, middleware,
dependency injection, security, background processing, databases, observability, testing, and a
complete API engineering platform — all with a consistent, discoverable API.

The core idea is simple: **do the maximum amount of useful work with the minimum amount of
complexity.** You get a full-featured API platform without surrendering control to opaque
abstractions.

### Design principles

- **Typed and explicit** — Python type hints drive validation, serialization, and the OpenAPI schema
- **Async-native** — built on async/await from the ground up, with sync fallbacks where appropriate
- **Composable** — middleware, dependencies, and plugins snap together without boilerplate
- **Secure by default** — rate limiting, request limits, secret redaction, and security headers are built in
- **Production-ready** — health checks, graceful shutdown, multi-worker support, and observability

## Architecture Overview

UltraF is organized into distinct layers that each have a clear responsibility:

```
┌─────────────────────────────────────────────────────────┐
│                    Your Application                      │
│   @app.get, @app.post, middleware, dependencies, ...     │
├─────────────────────────────────────────────────────────┤
│                   UltraF Framework (Python)              │
│   Routing · Validation · Serialization · DI · Security  │
├─────────────────────────────────────────────────────────┤
│              Interfaces (ASGI / WSGI)                   │
│           Runs on Uvicorn or any ASGI/WSGI server        │
├─────────────────────────────────────────────────────────┤
│            Native Runtime (Rust via C ABI)               │
│         High-performance request handling                 │
├─────────────────────────────────────────────────────────┤
│         Background Worker (Go) · UltraF Studio           │
│         Durable tasks · Embedded API platform             │
└─────────────────────────────────────────────────────────┘
```

| Layer | Technology | Purpose |
| --- | --- | --- |
| **Application core** | Python | Decorators, routing, middleware, DI, validation, serialization |
| **Runtime** | Rust (native) | High-performance request handling via a C ABI bridge |
| **Background worker** | Go | Isolated, durable background task processing |
| **Studio** | Python backend + React UI | Embedded API engineering environment at `/studio` |
| **Interfaces** | ASGI / WSGI | Run on Uvicorn, or behind any ASGI/WSGI server |

> **Source-only usage works without Rust.** You can run the full framework with
> `PYTHONPATH=python` and no native compilation. The Rust runtime is an optional
> performance enhancement.

## Prerequisites

| Requirement | Version | Notes |
| --- | --- | --- |
| **Python** | 3.11+ | Required |
| **Rust** | stable | Required only for native (`Maturin`) package builds |
| **Node.js** | 22+ | Required only to build Studio web assets |

## Installation

### From source (recommended for development)

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
. .venv/bin/activate

# 2. Install with development dependencies
pip install -e '.[dev]'

# 3. Build the Studio web assets
python tools/build_studio.py
```

### From PyPI (when published)

```bash
pip install ultraf-api
```

### Source-only (no Rust compilation)

```bash
git clone https://github.com/mikel-lisam/UltraF-API.git
cd UltraF-API
export PYTHONPATH=/path/to/UltraF-API/python
```

## Your First Application

Create a file called `app.py`:

```python
from ultraf import Application, get, post

app = Application(title="My API")

@app.get("/")
def index():
    return {"message": "Hello from UltraF"}

@app.get("/users/{user_id:int}")
def get_user(user_id: int):
    return {"id": user_id, "name": f"User {user_id}"}

@app.post("/users")
async def create_user(request):
    data = await request.json()
    return {"created": data}, 201
```

Each `@app.<method>` decorator maps an HTTP method and path to an endpoint function. Path
parameters use `{name}` syntax, and converters like `{user_id:int}` validate and coerce the type.

## Running the Server

### Development server (with live reload)

```bash
ultraf dev app.py:app --reload
```

The server starts at `http://127.0.0.1:8000` with automatic reloading on file changes.

### Production server

```bash
# Single process
ultraf run app.py:app --host 0.0.0.0 --port 8000

# Multi-worker (requires an importable module:app)
ultraf run app.py:app --host 0.0.0.0 --port 8000 --workers 4
```

Built-in **`/health/live`** and **`/health/ready`** endpoints are available automatically.
Register custom readiness checks via `app.state.health_registry` for dependency-aware health
reporting. See [Health Checks](health-checks.md).

## The UltraF Studio

Every UltraF application ships with the **UltraF Studio** — a complete API engineering platform
served at `/studio` on the same host and port. No separate installation or configuration needed.

Start the server and visit `http://127.0.0.1:8000/studio` to access:

- **API Explorer** — discover routes, inspect schemas, send requests
- **API Client** — build and test HTTP requests with native/browser execution
- **Collections** — organize and export reusable request sets
- **Test Center** — build and run visual API tests
- **Performance Lab** — run load tests and inspect latency metrics
- **Realtime Lab** — test WebSocket connections
- **Observatory** — inspect logs, events, and request diagnostics

The server logs will print the exact Studio URL on startup, for example:

```
ULTRA-F Studio is available at http://localhost:8000/studio
Studio is also reachable at http://0.0.0.0:8000/studio on all interfaces
```

See [Studio Overview](studio.md) for the complete feature tour.

## Project Structure

A typical UltraF project:

```
my-api/
├── app.py              # Application entry point with routes
├── models.py           # Pydantic-compatible models
├── config.py           # Configuration and settings
├── security.py         # Authentication and authorization
├── tasks.py            # Background tasks
├── .env                # Environment variables (gitignored)
└── tests/
    ├── test_routes.py
    └── test_models.py
```

## Next Steps

Now that you have a running application, explore the full ecosystem:

| Guide | What you'll learn |
| --- | --- |
| [Routing](routing.md) | Path parameters, converters, route groups, versioning, and named routes |
| [Request Handling](request-handling.md) | Access query, headers, cookies, body, and path data |
| [Response Handling](response-handling.md) | JSON, text, HTML, redirects, files, streaming, and SSE |
| [Validation](validation.md) | Typed models, field validators, and serialization |
| [Dependency Injection](dependency-injection.md) | Scope-aware injection, overrides, and cleanup |
| [Middleware](middleware.md) | The composable request/response pipeline |
| [Security](security.md) | Authentication, authorization, CSRF, CORS, rate limiting |
| [Database](database.md) | Engines, drivers, migrations, and transactions |
| [Background Tasks](background-tasks.md) | Scheduled tasks, retries, and dead-letter queues |
| [WebSockets](websockets.md) | Real-time bidirectional communication |
| [Streaming](streaming.md) | Response streaming and chunked transfer |
| [Testing](testing.md) | Test client, fixtures, and assertions |
| [Configuration](configuration.md) | Profiles, settings, and environment variables |
| [Deployment](deployment.md) | Docker, Kubernetes, and cloud platforms |
| [Studio Overview](studio.md) | The complete Studio platform |

---

<p align="center">
  <em>You've taken the first step. UltraF handles the complexity — you build the features.</em>
</p>
