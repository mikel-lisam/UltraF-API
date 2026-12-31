# Render

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Deploy UltraF on Render — a managed cloud platform. This guide covers the provided Render service
definition, how to configure it, and the key settings for a production deployment.

## Table of Contents

- [Render Overview](#render-overview)
- [Service Definition](#service-definition)
- [Web Service](#web-service)
- [Worker Service](#worker-service)
- [Environment Variables](#environment-variables)
- [Database](#database)
- [Health Checks](#health-checks)
- [Deployment Flow](#deployment-flow)

## Render Overview

`deployments/render/render.yaml` defines the Render service configuration for UltraF. It declares
two services:

| Service | Type | Purpose |
| --- | --- | --- |
| **Web** | Web Service (Python) | The UltraF API |
| **Worker** | Worker Service (Go) | The background task worker |

## Service Definition

The `render.yaml` file declares the services, their runtime, start commands, and health checks.
Connect the repository to Render and it will auto-detect the configuration.

## Web Service

The web service runs the UltraF API with the Python start command:

```yaml
# deployments/render/render.yaml (excerpt)
services:
  - name: ultraf-web
    type: web
    plan: free  # or a larger plan
    runtime: python
    buildCommand: pip install -r requirements.txt
    startCommand: ultraf run main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: ULTRAF_HOST
        value: 0.0.0.0
```

### Key settings

| Setting | Value | Notes |
| --- | --- | --- |
| **Type** | `web` | HTTP service, gets a public URL |
| **Runtime** | `python` | Uses the Python runtime |
| **Build command** | `pip install -r requirements.txt` | Installs dependencies |
| **Start command** | `ultraf run main:app --host 0.0.0.0 --port $PORT` | Render sets `$PORT` |

### Bind to the correct host

Render assigns a dynamic port via `$PORT`. The start command must bind to `0.0.0.0` (not
`127.0.0.1`) so the platform's proxy can reach the service.

## Worker Service

The worker service runs the Go background worker:

```yaml
  - name: ultraf-worker
    type: worker
    plan: free
    runtime: docker
    image: ultraf-worker:latest
    startCommand: ./ultraf-worker
    envVars:
      - key: ULTRAF_QUEUE_URL
        value: redis://<redis-host>:6379/0
```

The worker reads `ULTRAF_QUEUE_URL` to connect to the distributed task queue (Redis). Build and
push the worker image before connecting the worker service to it.

## Environment Variables

Provide secrets and configuration as encrypted environment variables in the Render dashboard.
**Never commit secrets** to the repository.

### Required secrets

| Variable | Purpose |
| --- | --- |
| `ULTRAF_SECRET_KEY` | Signing secret for JWT, sessions, CSRF |
| `ULTRAF_DATABASE_URL` | Database connection URL |
| `ULTRAF_QUEUE_URL` | Redis URL for the task queue (worker) |

### Configuration variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ULTRAF_HOST` | `0.0.0.0` | Bind address |
| `ULTRAF_PORT` | `$PORT` | HTTP port (Render sets `$PORT`) |
| `ULTRAF_DEBUG` | `false` | Debug mode |
| `ULTRAF_LOG_LEVEL` | `info` | Log level |

### Adding environment variables

In the Render dashboard, go to the service's **Environment** tab and add variables. Mark sensitive
values as secrets (Render encrypts them at rest).

## Database

For production, use a managed database (e.g., Render's managed PostgreSQL). Create the database,
then set `ULTRAF_DATABASE_URL` to point at it:

```bash
ULTRAF_DATABASE_URL="postgresql://user:password@host:5432/ultradb"
```

Run migrations after the database is provisioned:

```bash
ultraf database migrate main:app --directory migrations
```

## Health Checks

Configure the web service's health check path to `/health` in the Render dashboard:

```
Health Check Path: /health
```

Render polls this endpoint to determine if the service is healthy. The endpoint returns **200** when
healthy and **503** when unhealthy.

See [Health Checks](health-checks.md) for the health system details.

## Deployment Flow

1. **Connect the repository** to Render
2. **Configure services** — Render auto-detects `render.yaml`
3. **Add environment variables** — secrets and configuration in the dashboard
4. **Provision the database** — use a managed PostgreSQL
5. **Deploy** — Render builds and deploys automatically on each push
6. **Run migrations** — via a one-off job or CI step

### Running migrations as a one-off job

Create a one-off job in Render to run migrations before or after deployment:

```
ultraf database migrate main:app --directory migrations
```

## Summary

- `deployments/render/render.yaml` defines the web and worker services
- The **web service** uses the Python runtime and `ultraf run main:app --host 0.0.0.0 --port $PORT`
- The **worker service** runs the Go worker with `ULTRAF_QUEUE_URL`
- Provide **secrets as encrypted environment variables** — never commit them
- Use a **managed database** for production
- Set the **health check path** to `/health`
- Run **migrations** via a one-off job or CI

See [Deployment](deployment.md) for the full production guide, [Docker](docker.md) for container
deployment, and [Configuration](configuration.md) for all configuration options.
