# UltraF API

<p align="center">
  <img src="docs/assets/ultra-f-api.png" alt="UltraF API logo" width="520" />
</p>

<p align="center">
  <em><strong>Maximum capability. Minimum complexity. Engineered without compromise.</strong></em>
</p>

<p align="center">
  <a href="https://github.com/mikel-lisam/UltraF-API/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-2b6fff" alt="License" /></a>
  <a href="https://github.com/mikel-lisam/UltraF-API/blob/main/README.md"><img src="https://img.shields.io/badge/readme-complete-2b6fff" alt="Readme" /></a>
  <a href="docs/index.md"><img src="https://img.shields.io/badge/docs-live-2b6fff" alt="Docs" /></a>
  <img src="https://img.shields.io/badge/python-3.11+-2b6fff" alt="Python" />
</p>

---

UltraF is a **Python-first backend framework** built on a native Rust runtime architecture, exposed through a C ABI, backed by a Go worker service, and shipped with the **UltraF Studio** — a complete, bundled API engineering platform for exploring, testing, and debugging your applications in real time.

> [!IMPORTANT]
> **Beta testing mode.** UltraF is currently in **beta**. The API is feature-complete and stable for day-to-day use, but may undergo breaking changes as the framework matures toward a stable release. Feedback from early adopters is welcome and directly shapes the roadmap.

**Founded by [Edusei Mikel Lisamba](https://github.com/mikel-lisam)** under **NURIØN DEV LABS**.

## Table of Contents

- [Overview](#overview)
- [Repository Layout](#repository-layout)
- [Quick Start](#quick-start)
- [Core Capabilities](#core-capabilities)
- [UltraF Studio](#ultraF-studio)
- [Testing](#testing)
- [Documentation](#documentation)
- [Community & Support](#community--support)
- [License](#license)

## Overview

UltraF combines the ergonomic expressiveness of Python with the performance of a native Rust runtime. It gives you a coherent, batteries-included toolkit for building production HTTP services: routing, validation, middleware, dependency injection, security, background processing, databases, observability, and testing — all with a consistent, discoverable API.

The framework is designed around a single principle: **do the maximum amount of useful work with the minimum amount of complexity**. You get a full-featured API platform without surrendering control to opaque abstractions.

### Architecture at a glance

| Layer | Technology | Purpose |
| --- | --- | --- |
| **Application core** | Python | Decorators, routing, middleware, DI, validation, serialization |
| **Runtime** | Rust (native) | High-performance request handling via a C ABI bridge |
| **Background worker** | Go | Isolated, durable background task processing |
| **Studio** | Python backend + React UI | Embedded API engineering environment |
| **Interfaces** | ASGI / WSGI | Run on Uvicorn, or behind any ASGI/WSGI server |

## Repository Layout

```
UltraF-API/
├── python/ultraf/            # Python framework core + Studio backend
├── native/rust/              # Native Rust workspace (runtime)
├── native/c/                 # C ABI and compatibility tests
├── services/ultraf-worker/   # Go background worker service
├── studio-ui/                # Studio web application (React + Vite)
├── tests/                    # Unit, integration, security, conformance, deployment tests
├── deployments/              # Docker, Kubernetes, cloud-run, Fly, Render configs
├── configs/                  # Environment-specific configuration profiles
├── docs/                     # User guide, API reference, architecture, and guides
├── examples/                 # Runnable example applications
└── benchmarks/               # Performance benchmark scenarios and tooling
```

## Quick Start

### Prerequisites

- **Python 3.11+**
- **Rust toolchain** — required only for native (`Maturin`) package builds
- **Node.js 22+** — required only to build Studio web assets

> Source-only Python usage works with `PYTHONPATH=python` and does not require Rust compilation.

### Install and run

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
. .venv/bin/activate

# 2. Install with development dependencies
# (editable installs build the native extension via maturin and therefore
#  require a Rust toolchain; for Python-only development, install the
#  runtime dependencies and use PYTHONPATH=python instead)
pip install -e '.[dev]'

# 3. Build the Studio web assets
python tools/build_studio.py

# 4. Start the development server with live reload
ultraf dev examples/hello-world/main.py:app --reload
```

Your application is now live at `http://127.0.0.1:8000`, and the **UltraF Studio** is available at `http://127.0.0.1:8000/studio`.

### A minimal application

```python
from ultraf import Application, get

app = Application()

@app.get("/hello")
def hello():
    return {"message": "Hello from UltraF"}
```

### Production server

```bash
# Single process
ultraf run examples/hello-world/main.py:app --host 0.0.0.0 --port 8000

# Multi-worker (requires an importable module:app location)
ultraf run examples/hello-world/main.py:app --host 0.0.0.0 --port 8000 --workers 4
```

Built-in **`/health/live`** and **`/health/ready`** endpoints are available without any configuration. Register custom readiness checks via `app.state.health_registry` for dependency-aware health reporting.

## Core Capabilities

- **Routing engine** — Decorator-based routes, path parameters, converters, route groups, and versioning
- **Validation & serialization** — Pydantic-compatible models with typed fields and validators
- **Middleware** — Composable middleware pipeline with request/response interception
- **Dependency injection** — Scope-aware injection, overrides, and cleanup handlers
- **Security** — Authentication (JWT, OAuth2, OIDC, API keys, sessions), authorization, CSRF, CORS, rate limiting, SSRF protection, and secret redaction
- **Background processing** — Scheduled tasks, retries, dead-letter queues, and worker isolation
- **Database layer** — SQLite, PostgreSQL, MySQL, async drivers, migrations, and transactions
- **Observability** — Structured logging, metrics, tracing, health probes, and profiling
- **OpenAPI** — Automatic OpenAPI schema generation with examples and security schemes
- **Interfaces** — Full ASGI and WSGI adapters for maximum deployment flexibility

## UltraF Studio

UltraF Studio is a **bundled, embedded API engineering platform** served at `/studio` on the same host and port as your application. It requires no separate installation or configuration.

The Studio provides:

- **API Explorer** — Auto-discovered route registry with grouping, search, and one-click request loading
- **API Client** — Full HTTP request builder with native and browser execution modes
- **Collections** — Organize, export, and import reusable request collections
- **Test Center** — Visual API tests with assertions, chaining, and unified reporting
- **Performance Lab** — Concurrency-bounded load testing with p50/p95/p99 latency and throughput metrics
- **Realtime Lab** — WebSocket connection testing with live message inspection
- **Observatory** — Application logs, execution events, and request timeline diagnostics
- **Workspace persistence** — SQLite-backed storage with backup and restore

Start the Studio alongside your app with `ultraf dev` (auto-mounted in development mode) or `ultraf run --studio` (production mode). The server logs will indicate the exact Studio URL on startup.

## Testing

| Suite | Command | Location |
| --- | --- | --- |
| **Python** | `pytest tests/` | `tests/` |
| **Rust** | `cargo test --workspace` | `native/rust/` |
| **Go worker** | `go test ./...` | `services/ultraf-worker/` |
| **Studio UI** | `npm ci && npm run test` | `studio-ui/` |

The Python suite covers unit, integration, security, deployment, conformance, and compatibility testing — over **150 tests** across 87 files.

## Documentation

The full documentation is organized into focused sections:

| Section | Description |
| --- | --- |
| [Getting Started](docs/getting-started.md) | Installation, first application, and quickstart guides |
| [User Guide](docs/index.md) | In-depth guides for every framework feature |
| [API Reference](docs/api-reference/) | Detailed reference for each module |
| [Architecture](docs/architecture/) | Internal design, runtime, and system models |
| [Studio Guides](docs/studio.md) | Studio features, workflows, and security |
| [Deployment](docs/deployment.md) | Docker, Kubernetes, and cloud platform guides |

## Community & Support

- 📖 **Documentation** — Start at [`docs/index.md`](docs/index.md)
- 🐛 **Issues** — Report bugs at [GitHub Issues](https://github.com/mikel-lisam/UltraF-API/issues)
- 💬 **Discussions** — Ask questions and share ideas
- 🔒 **Security** — Report vulnerabilities via [SECURITY.md](SECURITY.md)

## License

UltraF is released under the **Apache License 2.0**. See [LICENSE](LICENSE) for the full text.

---

<p align="center">
  <em>Built with purpose by NURIØN DEV LABS · Maximum capability. Minimum complexity. Engineered without compromise.</em>
</p>
