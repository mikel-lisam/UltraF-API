# Roadmap

<p align="center">
  <img src="docs/assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

<p align="center">
  <em>The evolution of UltraF — from foundation to full ecosystem.</em>
</p>

The UltraF roadmap is organized into three phases, each building on the previous.
Progress is tracked with checkmarks and reviewed continuously.

## ✅ 0.1 — Foundation

The groundwork: a coherent Python framework with a complete Studio backend and web UI.

- [x] **Project structure and public API scaffold** — monorepo layout across Python, Rust, C, and Go
- [x] **Core routing and response types** — decorator-based routes, path parameters, converters, versioning
- [x] **Validation and serialization** — Pydantic-compatible models, typed fields, and validators
- [x] **Middleware pipeline** — composable request/response interception
- [x] **Dependency injection** — scope-aware injection, overrides, and cleanup handlers
- [x] **Security modules** — authentication, authorization, CSRF, CORS, rate limiting, SSRF protection
- [x] **Database layer** — SQLite, PostgreSQL, MySQL drivers, migrations, and transactions
- [x] **Background processing** — scheduler, worker, retries, and dead-letter queues
- [x] **Observability** — structured logging, metrics, tracing, health probes, and profiling
- [x] **OpenAPI generation** — automatic schema generation with examples and security schemes
- [x] **ASGI and WSGI adapters** — run on Uvicorn or any ASGI/WSGI server
- [x] **Studio backend and web UI scaffold** — collections, environments, requests, tests, execution
- [x] **Deployment examples** — Docker, Kubernetes, cloud-run, Fly, and Render configurations
- [x] **Documentation** — user guide, API reference, architecture, and guides
- [ ] **Native runtime performance optimization** — Rust-core request handling under load

## 🔄 0.2 — Studio Completion & Production Readiness

The Studio reaches full feature parity with the Technical Constitution, and the framework hardens for production.

- [x] **Complete Studio feature suite** — Explorer, API Client, Collections, Test Center, Performance Lab, Realtime Lab, Observatory
- [x] **Performance Lab backend** — real concurrency-bounded load-test engine with percentile metrics
- [x] **Workspace export/import** — full workspace round-tripping via Studio endpoints
- [x] **Backup and restore** — atomic backup creation and restore with SQLite file copy
- [x] **Server logs export** — developer-facing log export in JSON and plain-text formats
- [x] **Studio access logging** — startup banner indicating the Studio URL in server logs
- [x] **Studio UI redesign** — glassmorphism design system, command palette, activity panel, keyboard shortcuts
- [ ] **Complete observability and tracing integrations** — expanded OpenTelemetry and tracing depth
- [ ] **Expanded database drivers** — additional async drivers and ORM integrations
- [ ] **Additional deployment hardening** — enhanced multi-worker and graceful shutdown testing
- [ ] **Studio authentication hardening** — expanded auth provider configurations

## 🚀 0.3 — Ecosystem

Growth: broader integrations, generated tooling, and deeper developer workflows.

- [ ] **More framework integrations** — additional queue, cache, and message broker adapters
- [ ] **Generated client libraries** — typed client generation from OpenAPI schemas
- [ ] **Extended Studio testing workflows** — Python and JavaScript test runners, visual test generation, coverage reporting
- [ ] **Plugin system** — first-party and third-party plugin architecture for Studio extensions
- [ ] **CLI enhancements** — expanded diagnostics, project scaffolding, and deployment commands
- [ ] **Performance benchmarking suite** — automated, reproducible benchmark pipelines
- [ ] **Internationalization** — Studio UI localization and multi-language documentation
- [ ] **SDK releases** — official SDKs for additional languages and platforms

---

<p align="center">
  <em>UltraF is built in public. Follow the project on GitHub for the latest progress.</em>
</p>
