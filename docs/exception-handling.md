# Exception Handling

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

UltraF provides a robust exception handling system that transforms unhandled exceptions into
structured, consistent error responses. Developers can define custom exception handlers, use
decorator-based error handling, and control the error response format globally.

## Table of Contents

- [Exception Handling Overview](#exception-handling-overview)
- [Error Response Format](#error-response-format)
- [Global Exception Handler](#global-exception-handler)
- [Exception Handler Decorator](#exception-handler-decorator)
- [Registering Handlers](#registering-handlers)
- [Custom Exceptions](#custom-exceptions)
- [HTTP Exceptions](#http-exceptions)
- [Error Logging](#error-logging)

## Exception Handling Overview

When an exception is raised inside an endpoint and not caught, UltraF's exception handling system
catches it and converts it into a structured JSON error response. This ensures:

- **Consistent error format** across all endpoints
- **Appropriate status codes** for different error types
- **No unhandled exceptions** reaching the client as raw stack traces
- **Automatic logging** of server errors

```
Endpoint raises exception → Exception middleware → Handler → JSON error response
```

## Error Response Format

Unhandled exceptions produce a standardized error response:

```json
{
  "error": {
    "message": "Internal server error",
    "type": "ServerError",
    "code": 500
  }
}
```

For HTTP exceptions (4xx/5xx), the format includes additional context:

```json
{
  "error": {
    "message": "Product not found",
    "type": "NotFoundError",
    "code": 404
  }
}
```

## Global Exception Handler

Register a global handler to transform all unhandled exceptions:

```python
from ultraf.exceptions.handlers import register_exception_handler
from ultraf.responses import JSONResponse

async def global_exception_handler(request, exc):
    return JSONResponse(
        {
            "error": {
                "message": "Something went wrong",
                "type": exc.__class__.__name__,
                "code": 500,
            }
        },
        status_code=500,
    )

# Register globally
register_exception_handler(global_exception_handler)
```

### Handler signature

An exception handler is an async function:

```python
async def handler(request: Request, exc: Exception):
    """request: the incoming Request object.
    exc: the exception that was raised.
    Returns: a Response object.
    """
    ...
```

## Exception Handler Decorator

Use `@handle_errors` on a specific endpoint to handle exceptions locally:

```python
from ultraf.exceptions.handlers import handle_errors

@app.get("/users/{user_id}")
@handle_errors
async def get_user(user_id: int):
    # Any exception raised here is caught and transformed
    user = get_user_by_id(user_id)
    if user is None:
        raise ValueError(f"User {user_id} not found")
    return {"user": user}
```

### With custom handling

```python
from ultraf.exceptions.handlers import handle_errors

@app.get("/users/{user_id}")
@handle_errors(
    exceptions=[ValueError, KeyError],
    handler=lambda req, exc: JSONResponse(
        {"error": {"message": str(exc), "type": exc.__class__.__name__, "code": 404}},
        status_code=404,
    ),
)
async def get_user(user_id: int):
    user = get_user_by_id(user_id)
    if user is None:
        raise ValueError(f"User {user_id} not found")
    return {"user": user}
```

## Registering Handlers

### Registering for specific exception types

```python
from ultraf.exceptions.handlers import register_exception_handler
from ultraf.exceptions import HTTPException
from ultraf.responses import JSONResponse

async def http_exception_handler(request, exc):
    return JSONResponse(
        {
            "error": {
                "message": exc.detail,
                "type": "HTTPError",
                "code": exc.status_code,
            }
        },
        status_code=exc.status_code,
    )

# Register for HTTPException
register_exception_handler(HTTPException, http_exception_handler)
```

### Multiple exception types

```python
async def validation_handler(request, exc):
    return JSONResponse(
        {
            "error": {
                "message": "Validation failed",
                "type": "ValidationError",
                "code": 422,
                "details": exc.details if hasattr(exc, "details") else [],
            }
        },
        status_code=422,
    )

register_exception_handler(ValidationError, validation_handler)
register_exception_handler(HTTPException, http_exception_handler)
```

## Custom Exceptions

Define custom exceptions for your application:

```python
class ProductNotFoundError(Exception):
    def __init__(self, product_id):
        self.product_id = product_id
        super().__init__(f"Product {product_id} not found")

class InsufficientStockError(Exception):
    def __init__(self, requested, available):
        self.requested = requested
        self.available = available
        super().__init__(f"Only {available} items available, {requested} requested")
```

### Handling custom exceptions

```python
from ultraf.exceptions.handlers import register_exception_handler

async def product_not_found_handler(request, exc):
    return JSONResponse(
        {
            "error": {
                "message": str(exc),
                "type": "ProductNotFoundError",
                "code": 404,
                "product_id": exc.product_id,
            }
        },
        status_code=404,
    )

register_exception_handler(ProductNotFoundError, product_not_found_handler)
```

### Usage in endpoints

```python
@app.get("/products/{product_id}")
async def get_product(product_id: int):
    product = db.find_product(product_id)
    if product is None:
        raise ProductNotFoundError(product_id)
    return {"product": product}
```

## HTTP Exceptions

UltraF provides `HTTPException` for raising HTTP errors with a status code and detail:

```python
from ultraf.exceptions import HTTPException

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    user = get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return {"user": user}
```

### Common HTTP exceptions

```python
raise HTTPException(status_code=400, detail="Bad request")
raise HTTPException(status_code=401, detail="Authentication required")
raise HTTPException(status_code=403, detail="Permission denied")
raise HTTPException(status_code=404, detail="Resource not found")
raise HTTPException(status_code=422, detail="Validation failed")
raise HTTPException(status_code=429, detail="Rate limit exceeded")
raise HTTPException(status_code=500, detail="Internal server error")
```

## Error Logging

Server errors (5xx) are automatically logged. The logging system captures:

- The exception type and message
- The request method and path
- The stack trace

```python
# 500 errors are logged automatically at ERROR level
logger.error("Unhandled exception", exc_info=True)
```

### Custom error logging

```python
from ultraf.logging.logger import get_logger

logger = get_logger("ultraf.errors")

async def error_handler(request, exc):
    logger.error(
        "Request failed",
        extra={
            "method": request.method,
            "path": request.path,
            "error_type": exc.__class__.__name__,
            "error_message": str(exc),
        },
        exc_info=True,
    )
    return JSONResponse({"error": {"message": "Internal error", "code": 500}}, status_code=500)

register_exception_handler(Exception, error_handler)
```

## Summary

- **Unhandled exceptions** are transformed into structured JSON error responses automatically
- Register a **global handler** to control the error format for all endpoints
- Use **`@handle_errors`** to handle exceptions at the endpoint level
- Register handlers for **specific exception types** with `register_exception_handler`
- Define **custom exceptions** for domain-specific error handling
- Use **`HTTPException`** for raising HTTP errors with status codes
- Server errors (5xx) are **automatically logged** with full context

See [Status Codes](status-codes.md) for the full reference of HTTP status codes, [Validation](validation.md) for request validation errors, and [Middleware](middleware.md) for the error-handling middleware.
