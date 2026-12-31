# Health checks

Use `/health/live` for Kubernetes/container liveness and `/health/ready` for
readiness. Liveness does not depend on external services; readiness runs the
registered checks and returns `503` when they fail or time out.

```python
from ultraf import Application
from ultraf.observability.health import HealthRegistry

app = Application()
registry = HealthRegistry(timeout=2)
app.state.health_registry = registry

@registry.register("database")
async def database():
    # Return a boolean, "ok", or a mapping with a status field.
    return {"status": "ok"}
```

Checks run concurrently. Synchronous checks are kept off the event loop, and
failures are logged without exposing raw exception details in the response.
Applications can define their own routes with the same paths; those routes take
precedence over the built-in fallbacks.
