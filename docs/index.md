# UltraF Documentation

<p align="center">
  <img src="../assets/ultra-f-api.png" alt="UltraF API logo" width="280" />
</p>

<p align="center">
  <em><strong>Maximum capability. Minimum complexity. Engineered without compromise.</strong></em>
</p>

UltraF is a **typed Python web framework** with an optional native Rust runtime, a C ABI, a
Go background worker, and the **UltraF Studio** — a bundled API engineering platform. These
guides take you from installation to production deployment.

> [!IMPORTANT]
> **Beta testing mode.** UltraF is currently in **beta**. The API is feature-complete and stable
> for day-to-day use, but may undergo breaking changes as the framework matures toward a stable
> release. Feedback from early adopters is welcome and directly shapes the roadmap.

## Table of Contents

- [Getting Started](#getting-started)
- [Core Concepts](#core-concepts)
- [User Guides](#user-guides)
- [UltraF Studio](#ultraF-studio)
- [API Reference](#api-reference)
- [Architecture](#architecture)
- [Deployment](#deployment)
- [Reference](#reference)

---

## Getting Started

Start here if you're new to UltraF.

| Guide | Description |
| --- | --- |
| [Installation](installation.md) | Install UltraF and its dependencies |
| [Quickstart](quickstart.md) | Build and run a working application in minutes |
| [Your First Application](first-application.md) | Walk through a complete UltraF app |
| [Configuration](configuration.md) | Profiles, settings, environment variables, and secrets |
| [Testing](testing.md) | Unit, integration, and conformance testing workflows |
| [Deployment](deployment.md) | Production deployment strategies and platforms |

## Core Concepts

The foundational building blocks of every UltraF application.

| Topic | Description |
| --- | --- |
| [Routing](routing.md) | Decorator-based routing, path parameters, converters, and versioning |
| [Request Handling](request-handling.md) | Accessing query, headers, cookies, path, and body data |
| [Response Handling](response-handling.md) | JSON, text, HTML, redirects, files, streaming, and SSE |
| [Validation](validation.md) | Typed models, field validators, and serialization |
| [Dependency Injection](dependency-injection.md) | Scope-aware injection, overrides, and cleanup handlers |
| [Middleware](middleware.md) | Composable request/response interception pipeline |
| [Serialization](serialization.md) | Data serialization and format negotiation |
| [Status Codes](status-codes.md) | HTTP status code semantics and usage |

## User Guides

Deeper guides for specific framework capabilities.

| Topic | Description |
| --- | --- |
| [Security](security.md) | Security overview, hardening, and best practices |
| [Authentication](authentication.md) | JWT, OAuth2, OIDC, API keys, and sessions |
| [Authorization](authorization.md) | Permission-based access control and scopes |
| [Database](database.md) | Database engines, drivers, migrations, and transactions |
| [Background Tasks](background-tasks.md) | Scheduled tasks, retries, and dead-letter queues |
| [WebSockets](websockets.md) | Real-time bidirectional communication |
| [Streaming](streaming.md) | Response streaming and chunked transfer |
| [Server-Sent Events](server-sent-events.md) | SSE for one-way real-time updates |
| [Logging](logging.md) | Structured logging, formatters, and handlers |
| [Metrics](metrics.md) | Application metrics collection and reporting |
| [Tracing](tracing.md) | Distributed tracing and correlation |
| [Health Checks](health-checks.md) | Liveness and readiness probes |

## UltraF Studio

The bundled API engineering platform, served at `/studio`.

| Topic | Description |
| --- | --- |
| [Studio Overview](studio.md) | Complete Studio feature tour and setup |
| [API Explorer](studio-api-explorer.md) | Route discovery and request exploration |
| [Collections](studio-collections.md) | Organize, export, and import request collections |
| [Environments](studio-environments.md) | Manage variables and secrets per environment |
| [Visual Testing](studio-visual-testing.md) | Build and run visual API tests |
| [Execution Modes](studio-execution-modes.md) | Native and browser execution models |
| [Studio Security](studio-security.md) | Authentication, CSRF, and access control |

## API Reference

Detailed reference for each module and class.

| Reference | Description |
| --- | --- |
| [Application](api-reference/application.md) | The `Application` class and lifecycle |
| [CLI](api-reference/cli.md) | Command-line interface commands |
| [Configuration](api-reference/configuration.md) | Configuration system and profiles |
| [Database](api-reference/database.md) | Database engine, drivers, and integrations |
| [Decorators](api-reference/decorators.md) | Route, middleware, lifecycle, and websocket decorators |
| [Dependencies](api-reference/dependencies.md) | Injection, scopes, overrides, and cleanup |
| [Exceptions](api-reference/exceptions.md) | Exception hierarchy and handlers |
| [Middleware](api-reference/middleware.md) | Middleware base classes and built-ins |
| [Models](api-reference/models.md) | Model base, fields, validators, and serializers |
| [Requests](api-reference/requests.md) | Request object and component accessors |
| [Responses](api-reference/responses.md) | Response types and utilities |
| [Security](api-reference/security.md) | Authentication, authorization, and security primitives |
| [Testing](api-reference/testing.md) | Test client, fixtures, and assertions |

## Architecture

Internal design and system models.

| Topic | Description |
| --- | --- |
| [Architecture Overview](architecture/overview.md) | High-level system design and component map |
| [Routing Engine](architecture/routing-engine.md) | How routes are registered and dispatched |
| [Request Lifecycle](architecture/request-lifecycle.md) | A request's journey through the framework |
| [Concurrency Model](architecture/concurrency-model.md) | Async, threads, and worker concurrency |
| [Memory Management](architecture/memory-management.md) | Memory lifecycle and cleanup |
| [Error Boundaries](architecture/error-boundaries.md) | Exception isolation and handling |
| [Logging Pipeline](architecture/logging-pipeline.md) | Log capture, formatting, and routing |
| [Native Runtime](architecture/native-runtime.md) | The Rust-backed native runtime |
| [Python-Rust Bridge](architecture/python-rust-bridge.md) | The C ABI bridge between Python and Rust |
| [Deployment Model](architecture/deployment-model.md) | Multi-worker and deployment architectures |
| [Studio Architecture](architecture/studio-architecture.md) | Studio backend, storage, and UI architecture |

## Deployment

| Guide | Description |
| --- | --- |
| [Docker](docker.md) | Containerized deployment |
| [Kubernetes](kubernetes.md) | Kubernetes deployment and manifests |
| [Render](render.md) | Render platform deployment |
| [Environment Variables](environment-variables.md) | Environment variable reference |

## Reference

| Resource | Description |
| --- | --- |
| [Troubleshooting](troubleshooting.md) | Solutions to common issues and errors |
| [Migration Guides](migration-guides.md) | Guides for upgrading between versions |
| [Project Structure](project-structure.md) | Repository and package layout |
| [Contributing](../CONTRIBUTING.md) | How to contribute to UltraF |
| [Security Policy](../SECURITY.md) | Vulnerability reporting process |
| [Support](../SUPPORT.md) | Support channels and resources |

---

<p align="center">
  <em>Explore the docs, build something great, and let UltraF handle the complexity.</em>
</p>
