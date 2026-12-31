# Changelog

<p align="center">
  <img src="docs/assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

<p align="center">
  <em>All notable changes to the UltraF API project are documented in this file.</em>
</p>

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

_Nothing yet. Check the [Roadmap](ROADMAP.md) for upcoming work._

## [0.2.0] - 2026-12-31

### Added

- **UltraF Studio — complete framework** — Full embedded API engineering platform served at `/studio`
  - **API Explorer** with auto-discovered route registry, grouping, search, and one-click request loading
  - **API Client** with native and browser execution modes, response inspector, and auth support
  - **Collections** with backend export/import (`GET /studio/export`, `POST /studio/import`)
  - **Test Center** with visual tests, assertions, chaining, and unified reporting
  - **Performance Lab** — real backend load-test engine with p50/p95/p99 latency, throughput, and error-rate metrics (`POST /studio/performance`)
  - **Realtime Lab** — WebSocket connection testing with live message inspection
  - **Observatory** — application logs, execution events, and request timeline diagnostics
  - **Workspace persistence** — SQLite-backed storage with backup and restore endpoints (`POST /studio/backups`, `POST /studio/backups/restore`)
  - **Server logs export** — developer-facing `GET /studio/logs/export?format=json|txt` with attachment headers; `LogBuffer` captures Uvicorn access logs via lifespan re-attachment
- **Studio access logging** — Server startup banner logs Studio availability at `localhost` and `0.0.0.0/studio`
- **Command palette** (`Cmd+K`) and **activity panel** (`Cmd+J`) with keyboard shortcuts
- **Glassmorphism design system** with logo-derived color palette, pill-shaped buttons and panels
- **4 new Studio tests** covering Performance Lab and logs export (158 total Python tests)

### Changed

- **Studio UI redesigned** — modern, production-grade glassmorphism design across all pages
- **Performance Lab** now calls the real backend load-test endpoint (replaced client-side simulation)
- **Collections** export/import now use backend endpoints for persistence
- **Settings** — added backup/restore workspace controls

## [0.1.0] - 2026-12-31

### Added

- **Initial project scaffolding** across Python, Rust, C, and Go components
- **Python framework core** — routing, validation, middleware, security, and testing APIs
- **Studio backend** — collections, environments, requests, tests, execution, and history
- **Studio web UI** — React + Vite application with core pages
- **Database layer** — SQLite, PostgreSQL, and MySQL integrations with migrations
- **Background processing** — scheduler, worker, retries, and dead-letter queues
- **Observability** — logging, metrics, tracing, health checks, and profiling
- **OpenAPI** — automatic schema generation with examples and security schemes
- **Interfaces** — ASGI and WSGI adapters for deployment flexibility
- **Container and cloud deployment** examples (Docker, Kubernetes, cloud-run, Fly, Render)
- **Documentation** — user guide, API reference, architecture docs, and guides
- **Benchmark utilities** — performance scenarios and comparison tooling

[Unreleased]: https://github.com/mikel-lisam/UltraF-API/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/mikel-lisam/UltraF-API/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/mikel-lisam/UltraF-API/releases/tag/v0.1.0
