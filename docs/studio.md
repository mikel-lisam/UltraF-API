# UltraF Studio

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

The **UltraF Studio** is a bundled, embedded API engineering platform served at `/studio` on the
same host and port as your UltraF application. It requires no separate installation or
configuration — it ships with every UltraF deployment.

## Table of Contents

- [Studio Overview](#studio-overview)
- [Accessing the Studio](#accessing-the-studio)
- [Studio Navigation](#studio-navigation)
- [API Explorer](#api-explorer)
- [API Client](#api-client)
- [Collections](#collections)
- [Environments](#environments)
- [Test Center](#test-center)
- [Performance Lab](#performance-lab)
- [Realtime Lab](#realtime-lab)
- [Observatory](#observatory)
- [Command Palette & Activity](#command-palette--activity)
- [Studio Security](#studio-security)
- [Studio API](#studio-api)

## Studio Overview

The Studio is a complete workspace for exploring, testing, and managing your UltraF APIs. It
combines a React-based UI with a Python backend that executes requests in-process against your
application.

```
Browser → /studio → Studio UI (React) → Studio API (Python) → Your Application
```

### What the Studio does

- **Discovers** your routes and generates an OpenAPI schema automatically
- **Executes** requests in-process (native) or in the browser
- **Stores** collections, environments, requests, and tests in SQLite
- **Runs** load tests and visual tests
- **Inspects** logs, execution history, and request diagnostics

## Accessing the Studio

The Studio is served at `/studio` on the same port as your application:

```
http://localhost:8000/studio        # Local development
http://0.0.0.0:8000/studio          # All interfaces
```

The server logs indicate the exact URL on startup:

```
Starting UltraF on http://127.0.0.1:8000 (reload=False)
Studio available at http://127.0.0.1:8000/studio
```

### Studio configuration

The Studio is enabled by default. Configure it via `StudioConfig`:

```python
from ultraf.studio import StudioConfig, create_studio_app
from ultraf.studio.authentication import StudioAuthenticator

studio = create_studio_app(
    target_app,
    config=StudioConfig(
        enabled=True,
        authentication_required=True,
        storage_path="./var/studio.db",
        browser_execution_enabled=True,
        native_execution_enabled=True,
        max_history=500,
        max_response_bytes=1048576,
    ),
    authenticator=StudioAuthenticator({"admin": "change-me"}),
)
```

When `authentication_required=True` and no authenticator is configured, the
Studio refuses to start (fail-fast) rather than serving a UI nobody can log
into. Alternatively, set the `ULTRAF_STUDIO_USERNAME` and
`ULTRAF_STUDIO_PASSWORD` environment variables and the Studio builds its
authenticator from them.

### Mounting the Studio

Three ways to serve the Studio under `/studio` on your application:

- **`ultraf dev`** — mounts automatically in development mode
  (authentication off, loopback-friendly) unless `--no-studio` is passed or
  `ULTRAF_STUDIO=0`. `ultraf dev` prints the Studio URL.
- **`Application(studio=...)`** — pass `True`, `"development"`,
  `"production"`, a `StudioConfig`, or a dict to `Application(...)`, or call
  `app.mount_studio()` afterwards. The `ULTRAF_STUDIO` environment variable
  (`development` / `production` / `0`) selects the mode when the constructor
  argument is omitted — the CLI relies on this so reload/worker processes
  mount it too.
- **`ultraf run --studio`** — production mount (authentication required);
  credential via `ULTRAF_STUDIO_USERNAME`/`ULTRAF_STUDIO_PASSWORD` or an
  explicit authenticator in code.

Related environment variables: `ULTRAF_STUDIO_DB` (storage path),
`ULTRAF_STUDIO_SECRET_KEY`, `ULTRAF_STUDIO_ALLOWED_ORIGINS` (comma-separated),
`ULTRAF_STUDIO_ALLOWED_ORIGIN_PATTERNS` (comma-separated wildcard suffixes
such as `https://*.e2b.app`), and `ULTRAF_STUDIO_BROWSER_EXECUTION`.

## Studio Navigation

The Studio's left sidebar provides access to all modules:

| Module | Purpose |
| --- | --- |
| **Dashboard** | Overview of collections, environments, tests, and quick links |
| **API Explorer** | Discover routes and send requests |
| **API Client** | Build and execute HTTP requests |
| **Collections** | Organize and manage request collections |
| **Environments** | Manage variables and secrets per environment |
| **Test Center** | Build and run visual API tests |
| **Performance Lab** | Run load tests and inspect metrics |
| **Realtime Lab** | Test WebSocket connections |
| **Observatory** | Inspect logs, events, and request timelines |
| **Routes** | View the complete route registry |
| **Schemas** | Inspect OpenAPI schemas |
| **Runs & Reports** | Review persisted test runs |
| **Activity** | View recent Studio activity and execution history |
| **Logs** | Inspect captured application logs |
| **Settings** | Studio configuration, backup, and restore |

## API Explorer

The **API Explorer** automatically discovers all routes registered on your application and
displays them in a grouped, searchable registry:

- **Auto-discovery** — routes appear as soon as they're registered
- **Grouping** — routes are grouped by path prefix
- **Method badges** — color-coded HTTP method indicators
- **Search** — filter routes by path
- **One-click loading** — click a method badge to load the route into the request builder

See [Studio API Explorer](studio-api-explorer.md) for the complete guide.

## API Client

The **API Client** is a full HTTP request builder:

- **All HTTP methods** — GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS
- **Request building** — URL, headers, query parameters, path parameters, body
- **Authentication** — bearer, basic, API key, or none
- **Execution modes** — native (in-process) or browser
- **Response inspector** — status, headers, body, cookies, timing, size

### Execution modes

| Mode | How it works | When to use |
| --- | --- | --- |
| **Native** | Requests execute in-process against the UltraF application | Default — fastest, full access to app internals |
| **Browser** | Requests execute from the browser (subject to CORS) | Testing CORS behavior, external endpoints |

## Collections

**Collections** let you organize related requests into reusable groups:

- Create collections to group requests by feature, endpoint, or scenario
- Add requests to collections
- **Export** — download collections as JSON
- **Import** — upload JSON to restore collections
- **Search** — find collections by name

See [Studio Collections](studio-collections.md) for the complete guide.

## Environments

**Environments** manage variables and secrets per deployment target:

- Create environments for local, development, staging, and production
- Define variables (URLs, keys, tokens) per environment
- Switch between environments when executing requests
- Variables are substituted into URLs, headers, and bodies

See [Studio Environments](studio-environments.md) for the complete guide.

## Test Center

The **Test Center** provides visual API testing:

- Build tests with a visual builder or code
- Define assertions (status code, JSON path, headers, text)
- Chain requests and extract variables between steps
- Run tests individually or as a suite
- View pass/fail results with response details
- Export test definitions

See [Studio Visual Testing](studio-visual-testing.md) for the complete guide.

## Performance Lab

The **Performance Lab** runs real load tests against your application:

- **Virtual users** — configurable concurrent workers
- **Duration** — test length in seconds
- **Metrics** — total requests, throughput, p50/p95/p99 latency, min/max latency, error rate
- **Results** — detailed breakdown with pass/fail counts

```python
# The backend endpoint
POST /studio/performance
{
    "request": {"method": "GET", "url": "/api/users"},
    "virtual_users": 20,
    "duration": 10
}
```

The Performance Lab uses the native executor to run concurrent load tests in-process, with
concurrency-bounded execution to prevent resource exhaustion.

## Realtime Lab

The **Realtime Lab** tests WebSocket connections:

- Connect to WebSocket endpoints
- Send messages and inspect received messages in real time
- Monitor connection status (connected/disconnected)
- Inspect message history

This is invaluable for debugging WebSocket endpoints without writing a client. See
[WebSockets](websockets.md) for the server-side guide.

## Observatory

The **Observatory** provides diagnostic visibility:

| Tab | Contents |
| --- | --- |
| **Logs** | Application and server log entries with filtering |
| **Events** | Execution events (requests, test runs, etc.) |
| **Timeline** | Request lifecycle visualization |

### Logs export

Developers can **export server logs** in two formats:

- **Export .txt** — plain-text log file for sharing or debugging
- **Export .json** — structured JSON with format, version, count, and logs

The export is available on the Logs page and via the API:

```
GET /studio/logs/export?format=txt    # Plain text
GET /studio/logs/export?format=json   # Structured JSON
```

## Command Palette & Activity

### Command palette (⌘K)

Press **⌘K** (or Ctrl+K) to open the command palette:

- Search and navigate to any Studio page
- Quick access to all modules
- Keyboard navigation with arrow keys and Enter

### Activity panel (⌘J)

Press **⌘J** (or Ctrl+J) to toggle the activity panel:

- **Recent events** — recent execution activity
- **Server logs** — live log entries with filtering
- Auto-refreshes every 5 seconds

### Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| ⌘K / Ctrl+K | Open command palette |
| ⌘J / Ctrl+J | Toggle activity panel |

## Studio Security

The Studio has its own security model:

### Authentication

When `authentication_required=True`, all Studio routes (except `/studio/health` and `/studio/auth/token`)
require a valid bearer token:

```python
StudioConfig(
    authentication_required=True,
    # Login at /studio/auth/token with username/password
    # Returns an access token to use in the Authorization header
)
```

### CSRF protection

CSRF protection guards state-changing requests during authenticated sessions:

```python
StudioConfig(
    csrf_enabled=True,
)
```

The CSRF token is returned at login and must be included in state-changing requests via the
`x-csrf-token` header.

### Origin policy

Cross-origin requests are validated against an allowlist:

```python
StudioConfig(
    allowed_origins=["https://myapp.com"],
)
```

### Execution security

- **SSRF protection** — outbound requests are validated against an allowed-host list
- **Response limits** — max response size is configurable (`max_response_bytes`)
- **Timeout** — execution has a configurable timeout (`max_execution_seconds`)
- **Secret redaction** — sensitive headers are redacted in execution results and history

See [Studio Security](studio-security.md) for the complete guide.

## Studio API

The Studio exposes a REST API for programmatic access:

| Endpoint | Method | Description |
| --- | --- | --- |
| `/studio/health` | GET | Health check |
| `/studio/routes` | GET | Discovered routes |
| `/studio/openapi.json` | GET | OpenAPI schema |
| `/studio/collections` | GET/POST | List/create collections |
| `/studio/environments` | GET/POST | List/create environments |
| `/studio/execute` | POST | Execute a request |
| `/studio/tests` | GET/POST | List/create tests |
| `/studio/history` | GET | Execution history |
| `/studio/logs` | GET | Server logs |
| `/studio/logs/export` | GET | Export logs (json/txt) |
| `/studio/performance` | POST | Run a load test |
| `/studio/export` | GET | Export workspace data |
| `/studio/import` | POST | Import workspace data |
| `/studio/backups` | POST | Create a backup |
| `/studio/backups/restore` | POST | Restore from backup |
| `/studio/settings` | GET | Studio settings |

### Example: execute a request

```bash
curl -X POST http://localhost:8000/studio/execute \
    -H "Content-Type: application/json" \
    -d '{"method": "GET", "url": "/api/hello"}'
```

### Example: run a performance test

```bash
curl -X POST http://localhost:8000/studio/performance \
    -H "Content-Type: application/json" \
    -d '{"request": {"method": "GET", "url": "/api/hello"}, "virtual_users": 10, "duration": 5}'
```

## Summary

- The Studio is **bundled** — served at `/studio` with no separate installation
- It provides **API Explorer, API Client, Collections, Environments, Test Center, Performance Lab, Realtime Lab, and Observatory**
- Execution supports **native** (in-process) and **browser** modes
- **Command palette** (⌘K) and **activity panel** (⌘J) for fast navigation
- **Security** includes authentication, CSRF, origin policy, SSRF protection, and secret redaction
- A **REST API** allows programmatic access to all Studio features
- **Logs export** in JSON and TXT formats for developer debugging

See the individual Studio guides for detailed documentation on each module.
