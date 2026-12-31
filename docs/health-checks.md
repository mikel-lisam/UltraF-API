# Health Checks

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

UltraF provides a health check system for monitoring application and service health. Health checks
verify that dependencies (databases, caches, external services) are reachable and functioning,
and report the overall health status of the application.

## Table of Contents

- [Health Check Overview](#health-check-overview)
- [Health Status](#health-status)
- [Registering Health Checks](#registering-health-checks)
- [The Health Endpoint](#the-health-endpoint)
- [Writing Health Checks](#writing-health-checks)
- [Readiness vs Liveness](#readiness-vs-liveness)
- [Health Check Integration](#health-check-integration)

## Health Check Overview

Health checks answer the question: **"Is this application healthy?"** They verify:

- The application process is running
- Core dependencies (database, cache, message broker) are reachable
- Critical services are responsive

Health checks are used by:

- **Load balancers** to route traffic only to healthy instances
- **Orchestrators** (Kubernetes) for startup, liveness, and readiness probes
- **Monitoring systems** to alert on unhealthy states
- **The Studio** to display the health panel

## Health Status

Health checks return a status with one of three states:

| Status | Meaning | HTTP code |
| --- | --- | --- |
| `healthy` | All checks pass — the service is operational | 200 |
| `unhealthy` | A critical check failed — the service is not operational | 503 |
| `degraded` | Non-critical checks failed — reduced functionality | 200 (with warning) |

## Registering Health Checks

Register health checks with the application's health system:

```python
from ultraf.health.checks import health, HealthCheck

@health.check()
async def database_health():
    """Check database connectivity."""
    try:
        await db.ping()
        return True
    except Exception as e:
        return False

@health.check()
async def cache_health():
    """Check cache connectivity."""
    try:
        await cache.ping()
        return True
    except Exception:
        return False
```

## The Health Endpoint

Expose health checks via a dedicated endpoint:

```python
@app.get("/health", tags=["System"])
async def health_check():
    result = await health.check_all()
    return JSONResponse(result.to_dict())
```

### Health response

```json
{
  "status": "healthy",
  "checks": [
    {
      "name": "database",
      "status": "healthy",
      "message": "Database is reachable",
      "duration_ms": 2.3
    },
    {
      "name": "cache",
      "status": "healthy",
      "message": "Cache is reachable",
      "duration_ms": 0.8
    }
  ],
  "timestamp": "2026-12-31T12:00:00Z"
}
```

### Unhealthy response

```json
{
  "status": "unhealthy",
  "checks": [
    {
      "name": "database",
      "status": "unhealthy",
      "message": "Connection refused",
      "duration_ms": 1002.1
    }
  ],
  "timestamp": "2026-12-31T12:00:00Z"
}
```

## Writing Health Checks

A health check is an async function that returns `True` (healthy) or `False` (unhealthy), or
raises an exception:

### Simple health check

```python
@health.check()
async def database_health():
    """Check database connectivity."""
    try:
        await db.ping()
        return True
    except Exception as e:
        return False
```

### Health check with details

Return a `HealthCheckResult` for richer feedback:

```python
from ultraf.health.checks import HealthCheckResult

@health.check()
async def database_health():
    try:
        await db.ping()
        return HealthCheckResult(
            status="healthy",
            message="Database is reachable",
            metadata={"latency_ms": 2.3},
        )
    except Exception as e:
        return HealthCheckResult(
            status="unhealthy",
            message=f"Database error: {e}",
        )
```

### Dependency health check

```python
@health.check()
async def redis_health():
    """Check Redis connectivity."""
    try:
        await redis.ping()
        return True
    except redis.RedisError as e:
        return HealthCheckResult(status="unhealthy", message=str(e))
```

### Dependency injection in health checks

Health checks can use dependency injection:

```python
@health.check()
async def database_health(db=inject(get_db)):
    try:
        await db.ping()
        return True
    except Exception:
        return False
```

## Readiness vs Liveness

Kubernetes and orchestrators use two types of probes:

### Liveness probe

A **liveness probe** determines if the container should be restarted. If the liveness check
fails, the container is restarted:

```python
@app.get("/health/live")
async def liveness():
    """Liveness: is the process alive?"""
    return JSONResponse({"status": "alive"})
```

Liveness checks should be **lightweight** — just verify the process is responsive, not that all
dependencies are healthy.

### Readiness probe

A **readiness probe** determines if the container is ready to receive traffic. If readiness
fails, the container is removed from the load balancer's rotation:

```python
@app.get("/health/ready")
async def readiness():
    """Readiness: are dependencies ready?"""
    result = await health.check_all()
    return JSONResponse(result.to_dict(), status_code=200 if result.status == "healthy" else 503)
```

Readiness checks should verify **all dependencies** are functional.

### Startup probe

A **startup probe** determines if the container has finished starting up:

```python
@app.get("/health/startup")
async def startup():
    """Startup: has the app finished initializing?"""
    return JSONResponse({"status": "started"})
```

## Health Check Integration

### Kubernetes probes

Configure Kubernetes probes to use your health endpoints:

```yaml
# deployment.yaml
livenessProbe:
  httpGet:
    path: /health/live
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10

readinessProbe:
  httpGet:
    path: /health/ready
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 5

startupProbe:
  httpGet:
    path: /health/startup
    port: 8000
  failureThreshold: 30
  periodSeconds: 10
```

### Load balancer health checks

Configure your load balancer to poll the health endpoint:

```
GET /health  → 200 = healthy, 503 = unhealthy
```

### Monitoring integration

Monitor the health endpoint with your observability stack:

```python
# Poll health every 30 seconds
async def monitor_health():
    while True:
        response = await httpx.get("https://api.example.com/health")
        if response.status_code != 200:
            alert(f"Service unhealthy: {response.json()}")
        await asyncio.sleep(30)
```

## Summary

- Health checks verify that the application and its dependencies are healthy
- Three status states: **healthy**, **unhealthy**, **degraded**
- Register checks with `@health.check()` and expose them via a `/health` endpoint
- Use **liveness**, **readiness**, and **startup** probes for orchestrator integration
- Liveness = is the process alive (lightweight); readiness = are dependencies ready (full check)
- Configure Kubernetes probes to use your health endpoints
- Integrate with load balancers and monitoring systems

See [Deployment](deployment.md#health-checks) for production health check configuration, [Metrics](metrics.md) for quantitative monitoring, and [Tracing](tracing.md) for request-level observability.
