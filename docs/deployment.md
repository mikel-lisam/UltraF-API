# Deployment

UltraF deployments use a production ASGI server (Uvicorn), non-root containers,
health probes, and secrets supplied by the platform.

## HTTP health

Every application provides these fallback endpoints unless a user route with
the same path is registered:

- `/health/live` — process liveness; always returns `200` with `alive`.
- `/health/ready` — runs registered health checks and returns `503` when the
  application is not started or a check fails.
- `/health` — general service health with check details.

Register checks on an application-specific registry when needed:

```python
from ultraf.observability.health import HealthRegistry

registry = HealthRegistry(timeout=2)
app.state.health_registry = registry

@registry.register("database")
async def database_is_ready():
    return {"status": "ok"}
```

Do not put credentials or raw internal exception messages in health responses.

## Containers

Build from the repository root:

```bash
docker build -f deployments/docker/Dockerfile -t ultraf-api .
docker run --rm -p 8000:8000 \
  -e ULTRAF_SECRET_KEY="$(...)" \
  -e ULTRAF_DATABASE_URL="sqlite:////data/ultraf.db" \
  -v ultraf-data:/data \
  ultraf-api ultraf run main:app --host 0.0.0.0
```

The image builds the native wheel in a Rust stage and copies only the wheel
into the slim runtime. Replace `main:app` with your application. Use
`deployments/docker/compose.yaml` for development and
`compose.production.yaml` for an existing image deployment.

## Kubernetes

Review and replace example hosts and secrets, create the `ultraf-secrets`
Secret through your secret manager, then apply the kustomization:

```bash
kubectl apply -k deployments/kubernetes
```

The default database URL uses `/data`; the API pod has a writable `emptyDir`
mount. Use a persistent volume or an external database for durable data. The
manifests include readiness/liveness probes, resource limits, non-root security
contexts, network policy, disruption budget, and autoscaling.

## Other platforms

Render, Fly.io, Cloud Run, and systemd examples are under `deployments/`.
Supply database URLs, queue URLs, and signing secrets as encrypted environment
variables or secret-manager values; never commit real secrets.
