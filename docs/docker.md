# Docker

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Run UltraF in Docker for consistent, isolated deployments. This guide covers building images, using
the provided Dockerfiles, running containers, and the Compose setups for development and
production.

## Table of Contents

- [Docker Overview](#docker-overview)
- [Building the Image](#building-the-image)
- [Running the Container](#running-the-container)
- [Development Compose](#development-compose)
- [Production Compose](#production-compose)
- [Volumes and Persistence](#volumes-and-persistence)
- [Health Checks](#health-checks)
- [Worker Image](#worker-image)
- [Best Practices](#best-practices)

## Docker Overview

UltraF ships Dockerfiles in `deployments/docker/`:

| File | Purpose |
| --- | --- |
| `Dockerfile` | Production image: compiles the native extension in a pinned Rust stage, runs the wheel as UID/GID 10001 |
| `compose.yaml` | Development setup |
| `compose.production.yaml` | Production setup with health checks and restart policies |

## Building the Image

Build the production image from the repository root:

```bash
docker build -f deployments/docker/Dockerfile -t ultraf-api .
```

The build uses a multi-stage process:

1. **Rust stage**: compiles the native extension into a wheel
2. **Runtime stage**: installs the wheel and runs as a non-root user (UID/GID 10001)

## Running the Container

Run the production container:

```bash
docker run --rm -p 8000:8000 \
  -v ultraf-data:/data \
  ultraf-api ultraf run main:app --host 0.0.0.0 --port 8000
```

| Flag | Purpose |
| --- | --- |
| `-p 8000:8000` | Map container port 8000 to host port 8000 |
| `-v ultraf-data:/data` | Mount a volume at `/data` for the SQLite database |
| `ultraf run main:app` | The container's start command (override for your app) |

### Pointing at your application

Replace `main:app` with your application's import path. If your app lives in a different structure,
adjust the start command:

```bash
docker run --rm -p 8000:8000 \
  ultraf-api ultraf run app.main:app --host 0.0.0.0 --port 8000
```

## Development Compose

The development Compose setup (`deployments/docker/compose.yaml`) provides a local development
environment with the Rust toolchain and an editable install:

```bash
cd deployments/docker
docker compose up
```

This is useful for developing on UltraF itself with hot-reload and the native extension available.

## Production Compose

The production Compose setup (`deployments/docker/compose.production.yaml`) deploys the API and
worker images with health checks and restart policies:

```bash
cd deployments/docker
docker compose -f compose.production.yaml up -d
```

The production setup includes:

- **Health checks** on `/health/live` and `/health/ready`
- **Restart policies** (`unless-stopped`)
- **Resource limits** for the API and worker services
- **Environment configuration** via env files

## Volumes and Persistence

The default SQLite database lives at `/data`. Mount a volume to persist it:

```bash
docker run --rm -p 8000:8000 \
  -v ultraf-data:/data \
  ultraf-api
```

For other databases (PostgreSQL, MySQL), don't use the SQLite volume — configure
`ULTRAF_DATABASE_URL` to point at the external database.

### Named vs. bind mounts

| Type | Use |
| --- | --- |
| **Named volume** (`-v ultraf-data:/data`) | Preferred — Docker manages the lifecycle |
| **Bind mount** (`-v $(pwd)/data:/data`) | Useful for local development and debugging |

## Health Checks

The image exposes `/health/live` and `/health/ready` endpoints. The production Compose config
uses them for container health checks:

```yaml
healthcheck:
  test: ["CMD", "ultraf", "health", "check"]
  interval: 30s
  timeout: 5s
  retries: 3
```

Verify health manually:

```bash
curl http://localhost:8000/health/live
curl http://localhost:8000/health/ready
```

See [Health Checks](health-checks.md) for the health system in detail.

## Worker Image

The background task worker is a separate image built from a **static Go binary**. The repository's
Go-test and Docker workflows validate it in CI.

### Building the worker image

Run the Go and Docker workflows with Go and Docker available before deploying a worker image:

```bash
# From the repository root
go build -o ultraf-worker ./services/ultraf-worker
docker build -f deployments/docker/Dockerfile.worker -t ultraf-worker .
```

### Running the worker

```bash
docker run --rm \
  -e ULTRAF_QUEUE_URL="redis://redis:6379/0" \
  ultraf-worker
```

The worker reads `ULTRAF_QUEUE_URL` to connect to the distributed task queue (Redis).

## Best Practices

### Use non-root images

The production image runs as UID/GID 10001 (non-root). Don't override this in custom images.

### Set resource limits

Configure memory and CPU limits in Compose:

```yaml
deploy:
  resources:
    limits:
      memory: 512M
      cpus: "0.5"
```

### Use environment variables for configuration

Don't bake secrets into images. Pass them at runtime:

```bash
docker run --rm -p 8000:8000 \
  -e ULTRAF_SECRET_KEY="$SECRET_KEY" \
  -e ULTRAF_DATABASE_URL="postgresql://user:pass@db:5432/app" \
  ultraf-api
```

### Keep images small

The production image only includes the runtime — no build tools or development dependencies. Build
with `--target` if you need a specific stage.

### Pin base image versions

Pin the base image tag in your custom Dockerfile to avoid unexpected updates:

```dockerfile
FROM python:3.12-slim AS runtime
```

## Summary

- Build the production image from `deployments/docker/Dockerfile` — it compiles the native
  extension and runs as non-root
- Run with `docker run`, mapping ports and mounting volumes for the database
- Use `compose.yaml` for development and `compose.production.yaml` for production
- Mount a volume at `/data` to persist the default SQLite database
- The image exposes `/health/live` and `/health/ready` for health checks
- The worker image is a separate static Go binary
- Use environment variables for configuration, set resource limits, and keep images small

See [Deployment](deployment.md) for the full production guide, [Kubernetes](kubernetes.md) for K8s
deployment, and [Health Checks](health-checks.md) for health endpoint details.
