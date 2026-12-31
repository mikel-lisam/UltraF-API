# Building Authentication

## Goal

This guide shows how to building authentication with UltraF.

## Steps

1. Create an application and define its routes.
2. Add the required configuration and security settings.
3. Run the relevant tests and inspect the result.
4. Deploy with health checks and secret management enabled.

## Example

```python
from ultraf import Application

app = Application()

@app.get("/health")
def health():
    return {"status": "ok"}
```

## Next

- [Production readiness](production-readiness.md)
- [Testing with Studio](testing-with-studio.md)
