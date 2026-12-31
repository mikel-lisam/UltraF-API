# Middleware

Middleware wraps request handling asynchronously.

```python
from ultraf.middleware import BaseMiddleware

class Timer(BaseMiddleware):
    async def __call__(self, request, call_next):
        response = await call_next(request)
        response.headers["x-duration"] = "1"
        return response
```

Register middleware with `app.add_middleware(Timer)`. Included middleware covers CORS, security headers, request IDs, timing, compression, and error boundaries.
