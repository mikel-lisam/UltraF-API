# Middleware

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Middleware forms a composable pipeline that processes every request before it reaches your
endpoint and every response before it returns to the client. It's the foundation for cross-cutting
concerns like logging, authentication, CORS, compression, rate limiting, and timing.

## Table of Contents

- [What is Middleware?](#what-is-middleware)
- [The Middleware Pipeline](#the-middleware-pipeline)
- [Writing Middleware](#writing-middleware)
- [Middleware Order](#middleware-order)
- [Built-in Middleware](#built-in-middleware)
- [Using Middleware](#using-middleware)
- [Error Boundary Middleware](#error-boundary-middleware)

## What is Middleware?

Middleware is a function that wraps the request-handling process. Each middleware receives the
request, can inspect or modify it, calls the next middleware in the chain, and can inspect or
modify the response on the way back:

```
Request → [Middleware 1] → [Middleware 2] → [Endpoint] → [Middleware 2] → [Middleware 1] → Response
```

This onion-like model means middleware can act **before** the endpoint (pre-processing) and
**after** the endpoint (post-processing, response modification).

## The Middleware Pipeline

```python
from ultraf import Application

app = Application()

@app.get("/hello")
def hello():
    return {"message": "Hello"}
```

When a request hits `/hello`, it passes through every registered middleware, reaches the endpoint,
then passes back through the middleware in reverse order on the response path.

## Writing Middleware

A middleware is an async function with the signature `(request, call_next)`:

```python
async def add_header_middleware(request, call_next):
    # Pre-processing: before the endpoint runs
    print(f"Processing {request.method} {request.path}")

    # Call the next middleware or endpoint
    response = await call_next(request)

    # Post-processing: modify the response on the way back
    response.headers["x-processed"] = "true"
    return response
```

### Registering middleware

```python
app.middleware.add(add_header_middleware)
```

Or using the decorator style:

```python
@app.middleware
async def add_header_middleware(request, call_next):
    response = await call_next(request)
    response.headers["x-processed"] = "true"
    return response
```

## Middleware Order

Middleware runs in the order it's added. The first middleware added runs first on the request
and last on the response:

```python
app.middleware.add(first_middleware)   # runs first (request) / last (response)
app.middleware.add(second_middleware)  # runs second (request) / second-to-last (response)
app.middleware.add(third_middleware)   # runs last (request) / first (response)
```

**Request flow:** `first → second → third → endpoint`
**Response flow:** `endpoint → third → second → first`

This ordering matters. For example, a logging middleware added first will log the complete
request-response cycle, while a timing middleware added later will measure only the inner
processing time.

## Built-in Middleware

UltraF ships with production-grade middleware you can add with one line:

### CORS

Control cross-origin resource sharing:

```python
from ultraf.middleware.cors import CORSMiddleware

app.middleware.add(CORSMiddleware(
    allow_origins=["https://myapp.com", "https://app.myapp.com"],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["authorization", "content-type"],
    allow_credentials=True,
))
```

### Security headers

Add security headers automatically:

```python
from ultraf.middleware.security_headers import SecurityHeadersMiddleware

app.middleware.add(SecurityHeadersMiddleware())
# Adds: X-Content-Type-Options, X-Frame-Options, Strict-Transport-Security, etc.
```

### Request ID

Track every request with a unique ID:

```python
from ultraf.middleware.request_id import RequestIDMiddleware

app.middleware.add(RequestIDMiddleware())
# Each response gets an X-Request-ID header; the ID is available on request.state.request_id
```

### Compression

Compress response bodies:

```python
from ultraf.middleware.compression import GZipMiddleware

app.middleware.add(GZipMiddleware(min_size=1024))
# Responses larger than 1KB are gzip-compressed
```

### Timing

Measure request duration:

```python
from ultraf.middleware.timing import TimingMiddleware

app.middleware.add(TimingMiddleware())
# Adds an X-Response-Time header with the processing duration
```

### Rate limiting

Limit requests per client:

```python
from ultraf.middleware.limits import RateLimitMiddleware

app.middleware.add(RateLimitMiddleware(max_requests=100, window_seconds=60))
# Max 100 requests per 60 seconds per client IP
```

### Request size limits

Limit body and header sizes:

```python
from ultraf.middleware.limits import RequestLimitsMiddleware

app.middleware.add(RequestLimitsMiddleware(max_request_bytes=10 * 1024 * 1024, max_header_bytes=64 * 1024))
```

## Using Middleware

### Conditional middleware

Middleware can short-circuit a request and return a response directly, skipping the endpoint:

```python
async def block_internal_middleware(request, call_next):
    if request.header("x-internal-token") != settings.internal_token:
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    return await call_next(request)
```

### Middleware with configuration

Create middleware as a configurable class:

```python
class AuthMiddleware:
    def __init__(self, skip_paths: list[str]):
        self.skip_paths = skip_paths

    async def __call__(self, request, call_next):
        if request.path in self.skip_paths:
            return await call_next(request)
        token = request.header("authorization")
        if not token:
            return JSONResponse({"error": "Auth required"}, status_code=401)
        return await call_next(request)

app.middleware.add(AuthMiddleware(skip_paths=["/health", "/login"]))
```

## Error Boundary Middleware

The error boundary catches exceptions from middleware and endpoints, converting them into
proper HTTP error responses:

```python
from ultraf.middleware.error_boundary import ErrorBoundaryMiddleware

app.middleware.add(ErrorBoundaryMiddleware())
```

This ensures unhandled exceptions don't crash the server — they're caught, logged, and returned
as a structured **500** response. Combine with [custom exception handlers](exception-handling.md)
for fine-grained control.

## Summary

- Middleware wraps the request-response cycle in an onion model
- Write middleware as `async def (request, call_next)` functions
- Middleware runs in registration order on requests, reverse on responses
- UltraF provides built-in middleware: CORS, security headers, request ID, compression, timing, rate limiting, request limits
- Middleware can short-circuit requests or modify responses
- Use the error boundary to catch and format unhandled exceptions

See [Security](security.md) for authentication and authorization middleware, and [Configuration](configuration.md) for configuring middleware behavior.
