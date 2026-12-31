# Error Isolation

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Error isolation ensures that failures in one part of your application — a failing dependency, a
malformed request, a timeout in a third-party service — don't cascade and bring down the entire
application. UltraF provides several layers of isolation: middleware boundaries, per-request
handling, dependency isolation, and the error-handling middleware.

## Table of Contents

- [Error Isolation Overview](#error-isolation-overview)
- [Middleware Boundaries](#middleware-boundaries)
- [Endpoint Isolation](#endpoint-isolation)
- [Dependency Isolation](#dependency-isolation)
- [Background Task Isolation](#background-task-isolation)
- [Streaming Isolation](#streaming-isolation)
- [Error Boundaries](#error-boundaries)

## Error Isolation Overview

In a long-running server, one failing request must not affect others. UltraF isolates errors at
multiple levels:

| Layer | What it isolates | Mechanism |
| --- | --- | --- |
| **Middleware** | Failures in request processing | Each middleware is a boundary; errors are caught and handled |
| **Endpoint** | Failures in a single endpoint | Exceptions are caught by the error handler |
| **Dependency** | Failures in dependency resolution | DI resolves per-request; a failed dependency doesn't corrupt the container |
| **Background tasks** | Failures in async work | Tasks run independently; one failure doesn't stop others |
| **Streaming** | Failures during streaming | Errors mid-stream are contained; the response is finalized cleanly |

## Middleware Boundaries

Each middleware in the pipeline acts as a boundary. If a downstream component fails, the error
is caught at the nearest middleware boundary and handled — it doesn't propagate uncontrolled.

### The error-handling middleware

UltraF's error-handling middleware sits at the outermost layer of the request pipeline. It catches
any exception that escapes an endpoint and converts it into a structured error response:

```
Request → ErrorMiddleware → [CORS → Auth → Logging → ...] → Endpoint
```

If any middleware or endpoint raises an unhandled exception, the error middleware catches it:

```python
from ultraf.middleware.error_handling import ErrorHandlingMiddleware

# Registered automatically by default
app.add_middleware(ErrorHandlingMiddleware)
```

### Custom error boundary middleware

Create a middleware that isolates errors for a specific group of routes:

```python
from ultraf.middleware.base import BaseHTTPMiddleware
from ultraf.responses import JSONResponse

class ReportBoundary(BaseHTTPMiddleware):
    """Isolate errors in report-generating routes."""

    async def dispatch(self, request, call_next):
        if request.path.startswith("/reports"):
            try:
                return await call_next(request)
            except Exception as e:
                logger.error("Report generation failed", exc_info=True)
                return JSONResponse(
                    {"error": {"message": "Report generation failed", "code": 500}},
                    status_code=500,
                )
        return await call_next(request)
```

## Endpoint Isolation

Each endpoint runs in its own context. An exception in one endpoint is caught by the error
handler and does not affect other endpoints or subsequent requests.

### Automatic isolation

```python
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    # If this raises, the error handler catches it
    # and returns a 500 response — the server stays up
    return {"user": get_user_by_id(user_id)}
```

### Explicit isolation with @handle_errors

Use `@handle_errors` to catch specific exceptions at the endpoint level:

```python
from ultraf.exceptions.handlers import handle_errors

@app.get("/users/{user_id}")
@handle_errors
async def get_user(user_id: int):
    # Exceptions are caught and transformed to error responses
    return {"user": get_user_by_id(user_id)}
```

### Isolating third-party calls

Wrap calls to external services so they don't crash your endpoint:

```python
@app.get("/payment/{payment_id}")
async def get_payment(payment_id: int):
    try:
        return await payment_service.get(payment_id)
    except PaymentServiceTimeout:
        # Isolate the failure — return a controlled error, not a crash
        return JSONResponse(
            {"error": {"message": "Payment service unavailable", "code": 503}},
            status_code=503,
        )
    except PaymentServiceError as e:
        return JSONResponse(
            {"error": {"message": str(e), "code": 502}},
            status_code=502,
        )
```

## Dependency Isolation

Dependencies are resolved **per request**, so a failure resolving one dependency doesn't corrupt
the container for subsequent requests.

### Per-request resolution

```python
def get_db():
    """Resolved fresh for each request."""
    return Database("sqlite:///./app.db")

@app.get("/users")
async def list_users(db=inject(get_db)):
    # A fresh database connection for this request only
    return {"users": db.query("SELECT * FROM users")}
```

### Overriding dependencies in tests

In tests, you override dependencies without affecting the real container:

```python
def test_with_failing_db(app):
    def failing_db():
        raise RuntimeError("Database unavailable")

    app.dependency_overrides[get_db] = failing_db

    client = TestClient(app)
    response = client.get("/users")
    # The endpoint is isolated — the error is handled, not a crash
    assert response.status_code == 500

    app.dependency_overrides.clear()
```

## Background Task Isolation

Background tasks run independently of the request pipeline. A failure in one task doesn't
affect the request that triggered it or other background tasks.

### Task failure isolation

```python
from ultraf.background import task

@task(retries=3, backoff="exponential")
async def send_notification(user_id: int):
    # If this fails, it's isolated — other tasks continue
    # The retry mechanism handles transient failures
    await email_service.send(user_id, "Hello!")
```

### Task error handling

```python
from ultraf.background import task

@task
async def process_upload(file_id: int):
    try:
        file = get_file(file_id)
        result = process(file)
        return result
    except ProcessingError as e:
        # Log and mark the task as failed
        logger.error(f"Processing failed for {file_id}: {e}")
        # The task fails in isolation; the queue continues
        raise
```

See [Background Tasks](background-tasks.md#retries-and-backoff) for retry and dead-letter queue
behavior.

## Streaming Isolation

During streaming, errors that occur mid-stream are contained — the response is finalized cleanly
rather than leaving the connection in a broken state.

### Error handling in streams

```python
@app.get("/stream/{data_id}")
async def stream_data(data_id: int):
    async def generate():
        try:
            for chunk in fetch_chunks(data_id):
                yield chunk
        except DataError as e:
            # Isolate the error — log it and stop the stream cleanly
            logger.error(f"Stream error for {data_id}: {e}")
            # Stop yielding; the response is finalized

    return StreamingResponse(generate(), media_type="application/octet-stream")
```

### Disconnect handling

If the client disconnects during streaming, the generator is stopped gracefully:

```python
@app.get("/stream/{data_id}")
async def stream_data(data_id: int, request: Request = inject()):
    async def generate():
        async for chunk in fetch_chunks(data_id):
            if await request.is_disconnected():
                # Client disconnected — stop cleanly
                break
            yield chunk

    return StreamingResponse(generate(), media_type="application/octet-stream")
```

## Error Boundaries

### Global error boundary

The global error handler is the outermost boundary. It catches anything that escapes all other
layers:

```python
from ultraf.exceptions.handlers import register_exception_handler

async def global_handler(request, exc):
    logger.error("Unhandled exception", exc_info=True)
    return JSONResponse(
        {"error": {"message": "Internal server error", "code": 500}},
        status_code=500,
    )

register_exception_handler(Exception, global_handler)
```

### Layered boundaries

Combine multiple boundaries for defense in depth:

```
Endpoint-level (@handle_errors) → Route-group middleware → Global error handler
```

Each layer catches what escapes the one below, ensuring no error reaches the client unformatted.

## Summary

- **Error isolation** prevents a single failure from cascading through the application
- **Middleware boundaries** catch errors at each layer of the pipeline
- **Endpoint isolation** ensures one failing endpoint doesn't affect others
- **Dependency isolation** resolves dependencies per-request, so failures don't corrupt the container
- **Background tasks** run independently with retry and dead-letter handling
- **Streaming** isolates mid-stream errors and handles client disconnects gracefully
- **Error boundaries** can be layered for defense in depth

See [Exception Handling](exception-handling.md) for the error response format and handlers, [Middleware](middleware.md) for the pipeline, and [Background Tasks](background-tasks.md) for task isolation.
