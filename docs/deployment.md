# Deployment

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Deploying UltraF to production involves running the server with secure defaults, multiple workers,
proper configuration, and health checks. This guide covers the deployment workflow, container
deployment, and cloud platform integration.

## Table of Contents

- [Deployment Overview](#deployment-overview)
- [Pre-flight Checklist](#pre-flight-checklist)
- [Running in Production](#running-in-production)
- [Multi-Worker Deployment](#multi-worker-deployment)
- [Docker](#docker)
- [Kubernetes](#kubernetes)
- [Health Checks in Production](#health-checks-in-production)
- [Graceful Shutdown](#graceful-shutdown)
- [Cloud Platforms](#cloud-platforms)
- [Security Hardening](#security-hardening)

## Deployment Overview

A production UltraF deployment consists of:

```
Load Balancer / Reverse Proxy
        │
        ▼
  UltraF Server (multiple workers)
        │
        ├── Application (HTTP routes)
        ├── UltraF Studio (/studio)
        ├── Background Worker (Go)
        └── Database
```

| Component | Role |
| --- | --- |
| **UltraF server** | Handles HTTP requests, serves the app and Studio |
| **Background worker** | Processes scheduled and queued tasks |
| **Database** | Persistent storage (PostgreSQL recommended) |
| **Reverse proxy** | TLS termination, load balancing (nginx, Caddy, etc.) |

## Pre-flight Checklist

Before deploying to production:

- [ ] **Debug mode disabled** — `ULTRAF_DEBUG=false`
- [ ] **Secret key set** — strong, random `ULTRAF_SECRET_KEY`
- [ ] **Profile set to production** — `ULTRAF_PROFILE=production`
- [ ] **Database URL set** — use production database, not SQLite
- [ ] **CORS origins configured** — only your actual frontend origins
- [ ] **Studio authentication enabled** — `ULTRAF_STUDIO_AUTH=true`
- [ ] **Rate limiting enabled** — configure appropriate limits
- [ ] **Security headers enabled** — via middleware
- [ ] **Health checks configured** — register readiness checks
- [ ] **Logging configured** — structured JSON logging
- [ ] **Build Studio assets** — `python tools/build_studio.py`

## Running in Production

### Command-line

```bash
# Production server with 4 workers
ultraf run app.py:app --host 0.0.0.0 --port 8000 --workers 4
```

### Environment variables

```bash
export ULTRAF_PROFILE=production
export ULTRAF_HOST=0.0.0.0
export ULTRAF_PORT=8000
export ULTRAF_SECRET_KEY="$(openssl rand -hex 32)"
export ULTRAF_DATABASE_URL="postgresql://user:password@db-host:5432/mydb"
export ULTRAF_CORS_ORIGINS="https://myapp.com"
export ULTRAF_STUDIO_AUTH=true
export ULTRAF_DEBUG=false
```

## Multi-Worker Deployment

For production workloads, run multiple worker processes to handle concurrent requests:

```bash
# 4 workers
ultraf run app.py:app --host 0.0.0.0 --port 8000 --workers 4
```

### Worker considerations

| Consideration | Guidance |
| --- | --- |
| **Number of workers** | Typically 2–4× the number of CPU cores |
| **Studio state** | Each worker has its own in-memory Studio state; use a shared database for persistence |
| **Background tasks** | Run a single background worker to avoid duplicate task execution |
| **Connection pooling** | Each worker opens its own database connections; size the pool accordingly |

### Behind a reverse proxy

When running multiple workers behind a reverse proxy (nginx, Caddy, Traefik):

```nginx
# nginx.conf
upstream ultraf {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    server 127.0.0.1:8003;
}

server {
    listen 80;
    server_name api.myapp.com;

    location / {
        proxy_pass http://ultraf;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Docker

UltraF includes Docker deployment configuration.

### Building the image

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY pyproject.toml README.md ./
COPY python/ ./python/
RUN pip install --no-cache-dir .

# Copy application code
COPY app.py .

# Build Studio assets (optional)
RUN python tools/build_studio.py

# Run the server
CMD ["ultraf", "run", "app.py:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### Building and running

```bash
# Build the image
docker build -t ultraf-api .

# Run the container
docker run -d \
    -p 8000:8000 \
    -e ULTRAF_PROFILE=production \
    -e ULTRAF_SECRET_KEY="your-secret" \
    -e ULTRAF_DATABASE_URL="postgresql://user:pass@db:5432/mydb" \
    ultraf-api
```

### Docker Compose

```yaml
# docker-compose.yml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      ULTRAF_PROFILE: production
      ULTRAF_SECRET_KEY: ${SECRET_KEY}
      ULTRAF_DATABASE_URL: postgresql://user:pass@db:5432/mydb
    depends_on:
      - db

  db:
    image: postgres:16
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: mydb
    volumes:
      - pgdata:/var/lib/postgresql/data

  worker:
    build: .
    command: ["ultraf", "worker"]
    environment:
      ULTRAF_DATABASE_URL: postgresql://user:pass@db:5432/mydb
    depends_on:
      - db

volumes:
  pgdata:
```

## Kubernetes

UltraF includes Kubernetes manifests for production deployment.

### Deployment manifest

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ultraf-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ultraf-api
  template:
    metadata:
      labels:
        app: ultraf-api
    spec:
      containers:
        - name: api
          image: ultraf-api:latest
          ports:
            - containerPort: 8000
          env:
            - name: ULTRAF_PROFILE
              value: "production"
            - name: ULTRAF_SECRET_KEY
              valueFrom:
                secretKeyRef:
                  name: ultraf-secrets
                  key: secret-key
            - name: ULTRAF_DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: ultraf-secrets
                  key: database-url
          readinessProbe:
            httpGet:
              path: /health/ready
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 10
          livenessProbe:
            httpGet:
              path: /health/live
              port: 8000
            initialDelaySeconds: 15
            periodSeconds: 20
---
apiVersion: v1
kind: Service
metadata:
  name: ultraf-api
spec:
  selector:
    app: ultraf-api
  ports:
    - port: 80
      targetPort: 8000
```

### Applying the deployment

```bash
kubectl apply -f k8s/deployment.yaml
```

## Health Checks in Production

UltraF provides built-in health check endpoints for production monitoring:

| Endpoint | Purpose |
| --- | --- |
| `/health/live` | **Liveness** — the server is running. If this fails, restart the container |
| `/health/ready` | **Readiness** — the server is ready to serve. If this fails, remove from load balancing |

### Custom readiness checks

Register dependency-aware readiness checks:

```python
app.state.health_registry.register("database", check_database)
app.state.health_registry.register("cache", check_cache)

def check_database():
    with db.connect() as conn:
        conn.execute("SELECT 1")
    return True, "Database OK"
```

The `/health/ready` endpoint returns 200 only when all registered checks pass.

## Graceful Shutdown

UltraF handles graceful shutdown on SIGTERM and SIGINT:

1. Stop accepting new requests
2. Wait for in-flight requests to complete
3. Run cleanup handlers (close connections, etc.)
4. Exit

This ensures no requests are dropped during deployments or restarts. The shutdown timeout is
configurable:

```python
app = Application(shutdown_timeout=30)  # 30 seconds to drain
```

In Kubernetes, configure the termination grace period to be at least as long as the shutdown
timeout:

```yaml
spec:
  terminationGracePeriodSeconds: 35
```

## Cloud Platforms

UltraF deployment configurations are included for multiple cloud platforms:

| Platform | Location | Guide |
| --- | --- | --- |
| **Docker** | `deployments/docker/` | [Docker](docker.md) |
| **Kubernetes** | `deployments/kubernetes/` | [Kubernetes](kubernetes.md) |
| **Cloud Run** | `deployments/cloud-run/` | [Cloud Run](deployments/cloud-run/README.md) |
| **Fly.io** | `deployments/fly/` | [Fly](deployments/fly/README.md) |
| **Render** | `deployments/render/` | [Render](render.md) |

### Cloud Run

```bash
# Build and push the image
docker build -t gcr.io/PROJECT/ultraf-api .
docker push gcr.io/PROJECT/ultraf-api

# Deploy to Cloud Run
gcloud run deploy ultraf-api \
    --image gcr.io/PROJECT/ultraf-api \
    --platform managed \
    --region us-central1 \
    --min-instances 1 \
    --max-instances 10 \
    --set-env-vars ULTRAF_PROFILE=production
```

### Fly.io

```bash
# Deploy to Fly
fly launch --no-cache
fly deploy
fly scale count 4
```

### Render

Connect the repository on Render. Render automatically builds the Docker image and deploys it.
Set the environment variables in the Render dashboard.

## Security Hardening

### Production security checklist

- [ ] **TLS termination** — use HTTPS (reverse proxy or platform TLS)
- [ ] **Secret key** — use a strong, random secret (`openssl rand -hex 32`)
- [ ] **Studio authentication** — enable authentication for the Studio
- [ ] **CORS** — restrict to known origins only
- [ ] **Rate limiting** — enable appropriate limits
- [ ] **Security headers** — via `SecurityHeadersMiddleware`
- [ ] **No debug mode** — `ULTRAF_DEBUG=false`
- [ ] **Database credentials** — stored in secrets, not config files
- [ ] **Log redaction** — enabled (default)

### Recommended production settings

```toml
# configs/production.toml
[app]
debug = false
workers = 4

[security]
secret_key = "${ULTRAF_SECRET_KEY}"
cors_origins = ["https://myapp.com"]
rate_limit_requests = 100
rate_limit_window_seconds = 60

[studio]
enabled = true
authentication_required = true

[logging]
level = "info"
format = "json"
```

## Summary

- Run production with `ultraf run --workers N` for multi-worker deployments
- Use the production profile (`ULTRAF_PROFILE=production`) with secure defaults
- Docker and Kubernetes manifests are provided for containerized deployment
- Health checks (`/health/live`, `/health/ready`) integrate with Kubernetes probes
- Graceful shutdown ensures no requests are dropped during deployments
- Cloud platform configs are included (Cloud Run, Fly, Render)
- Follow the security hardening checklist for production readiness

See [Health Checks](health-checks.md) for detailed health check configuration, and [Docker](docker.md) / [Kubernetes](kubernetes.md) for platform-specific guides.
