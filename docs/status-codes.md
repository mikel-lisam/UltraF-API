# Status Codes

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

HTTP status codes are standardized responses that indicate the result of a request. UltraF lets you
set status codes on responses directly, through response classes, via `HTTPException`, and
automatically for validation errors. This guide covers every category and how to use them correctly.

## Table of Contents

- [How Status Codes Work in UltraF](#how-status-codes-work-in-ultraf)
- [1xx Informational](#1xx-informational)
- [2xx Success](#2xx-success)
- [3xx Redirection](#3xx-redirection)
- [4xx Client Errors](#4xx-client-errors)
- [5xx Server Errors](#5xx-server-errors)
- [Using Status Codes in UltraF](#using-status-codes-in-ultraf)
- [Status Code Best Practices](#status-code-best-practices)

## How Status Codes Work in UltraF

Every response in UltraF carries a status code. By default, successful endpoints return **200**.
You control the status code in several ways:

- **Response classes**: `JSONResponse`, `TextResponse`, `FileResponse`, etc. accept a `status_code`
- **Endpoint return**: return a response object with an explicit `status_code`
- **`HTTPException`**: raise it with a status code for error paths
- **Validation**: invalid requests automatically return **422**
- **Redirect helpers**: `redirect()` sets the appropriate 3xx code

## 1xx Informational

These codes indicate an interim response. They are rarely used in application code and are typically
handled automatically by the server.

| Code | Name | Meaning |
| --- | --- | --- |
| 100 | Continue | Client should continue with the request body |
| 101 | Switching Protocols | Protocol is being switched (e.g., WebSocket upgrade) |

UltraF handles 101 automatically when upgrading a WebSocket connection via `socket.accept()`.

## 2xx Success

These codes indicate the request was successfully received, understood, and accepted.

| Code | Name | Meaning | When to use in UltraF |
| --- | --- | --- | --- |
| 200 | OK | Successful request | Default for successful GET/PUT |
| 201 | Created | Resource created | After creating a new resource (POST) |
| 202 | Accepted | Request accepted, processing continues | Background task submission |
| 204 | No Content | Success with no body | Successful DELETE, or empty response |

### 200 OK

The default success code:

```python
@app.get("/users")
async def list_users():
    return {"users": get_users()}  # Returns 200
```

### 201 Created

Use for resource creation:

```python
@app.post("/users")
async def create_user(request: Request = inject()):
    data = await request.json()
    user = create_user(data)
    return {"id": user.id, "name": user.name}, 201
```

### 202 Accepted

Use when the request is accepted but processed asynchronously:

```python
@app.post("/reports")
async def generate_report():
    task_id = submit_background_task(generate_report_task)
    return {"task_id": task_id, "status": "accepted"}, 202
```

### 204 No Content

Use for successful responses with no body:

```python
@app.delete("/users/{user_id}")
async def delete_user(user_id: int):
    delete_user(user_id)
    return None, 204
```

## 3xx Redirection

These codes indicate the client needs to take additional action to complete the request.

| Code | Name | Meaning |
| --- | --- | --- |
| 301 | Moved Permanently | Resource has permanently moved to a new URL |
| 302 | Found | Resource temporarily moved (common for redirects) |
| 304 | Not Modified | Cached version is still valid |
| 307 | Temporary Redirect | Redirect preserving the request method |
| 308 | Permanent Redirect | Redirect preserving the request method |

### Using redirects

```python
from ultraf.responses import redirect

@app.get("/old-path")
async def old_path():
    # Returns 302 (default)
    return redirect("/new-path")

@app.get("/moved")
async def moved():
    # Returns 301 (permanent)
    return redirect("/new-location", status_code=301)
```

## 4xx Client Errors

These codes indicate the request contains bad syntax or cannot be fulfilled.

| Code | Name | Meaning | When to use |
| --- | --- | --- | --- |
| 400 | Bad Request | Malformed request syntax | Invalid input that isn't validation-level |
| 401 | Unauthorized | Authentication is required or failed | Missing/invalid credentials |
| 403 | Forbidden | Authenticated but not allowed | Missing permission |
| 404 | Not Found | Resource doesn't exist | Resource lookup failure |
| 405 | Method Not Allowed | Method not supported for the route | Wrong HTTP method on a valid path |
| 409 | Conflict | Request conflicts with current state | Duplicate, concurrent modification |
| 410 | Gone | Resource permanently removed | Deprecated/removed resource |
| 413 | Payload Too Large | Request body exceeds limit | Large upload without support |
| 415 | Unsupported Media Type | Content-Type not supported | Wrong media type |
| 422 | Unprocessable Content | Validation failed | Schema/constraint validation errors |
| 429 | Too Many Requests | Rate limit exceeded | Rate limiting |

### 401 Unauthorized

```python
from ultraf.exceptions import HTTPException

@app.get("/profile")
async def profile(request: Request = inject()):
    if not request.state.user:
        raise HTTPException(status_code=401, detail="Authentication required")
    return {"user": request.state.user}
```

### 403 Forbidden

```python
@app.delete("/users/{user_id}")
async def delete_user(user_id: int, request: Request = inject()):
    if not has_permission(request.state.user, "users:delete"):
        raise HTTPException(status_code=403, detail="Permission denied")
    return {"deleted": user_id}
```

### 404 Not Found

```python
@app.get("/products/{product_id}")
async def get_product(product_id: int):
    product = get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"product": product}
```

### 409 Conflict

```python
@app.post("/users")
async def create_user(request: Request = inject()):
    data = await request.json()
    if user_exists(data["email"]):
        raise HTTPException(status_code=409, detail="Email already registered")
    return {"user": create_user(data)}, 201
```

### 422 Unprocessable Content

Returned automatically when [validation](validation.md) fails. The response includes error details:

```json
{
  "error": {
    "message": "Validation failed",
    "type": "ValidationError",
    "code": 422,
    "details": [
      {
        "field": "email",
        "message": "Must be a valid email address"
      }
    ]
  }
}
```

### 429 Too Many Requests

Returned automatically when [rate limiting](security.md#rate-limiting) is configured:

```python
from ultraf.exceptions import HTTPException

# When rate limit is exceeded
raise HTTPException(status_code=429, detail="Rate limit exceeded")
```

## 5xx Server Errors

These codes indicate the server failed to fulfill a valid request.

| Code | Name | Meaning | When to use |
| --- | --- | --- | --- |
| 500 | Internal Server Error | Unexpected server error | Unhandled exception |
| 501 | Not Implemented | Method/feature not implemented | Unimplemented route |
| 502 | Bad Gateway | Invalid response from upstream | Upstream service error |
| 503 | Service Unavailable | Server temporarily unavailable | Maintenance, overload |
| 504 | Gateway Timeout | Upstream request timed out | Downstream service timeout |

### 500 Internal Server Error

Returned automatically when an unhandled exception occurs. The global exception handler
formats the response:

```json
{
  "error": {
    "message": "Internal server error",
    "type": "ServerError",
    "code": 500
  }
}
```

### 503 Service Unavailable

Use during maintenance or when the service is overloaded:

```python
@app.get("/data")
async def get_data():
    if is_maintenance_mode:
        raise HTTPException(status_code=503, detail="Service under maintenance")
    return {"data": fetch_data()}
```

## Using Status Codes in UltraF

### Returning a tuple with status code

The simplest way to set a status code:

```python
@app.post("/users")
async def create_user(request: Request = inject()):
    data = await request.json()
    user = create_user(data)
    return {"id": user.id}, 201

@app.delete("/users/{user_id}")
async def delete_user(user_id: int):
    delete_user(user_id)
    return None, 204
```

### Response classes

```python
from ultraf.responses import JSONResponse, TextResponse, FileResponse

# Explicit status code
return JSONResponse(data, status_code=201)

# Redirect
from ultraf.responses import redirect
return redirect("/new-path", status_code=301)
```

### HTTPException

```python
from ultraf.exceptions import HTTPException

raise HTTPException(status_code=404, detail="Not found")
raise HTTPException(status_code=400, detail="Bad request")
```

### Response model + status code

```python
@app.post("/users", response_model=UserResponse)
async def create_user(data: CreateUser):
    return create_user(data), 201
```

## Status Code Best Practices

### 1. Be semantically correct

Each status code has a specific meaning. Use the right one:

| Situation | Wrong | Correct |
| --- | --- | --- |
| Resource not found | 200 with error body | 404 |
| Validation failure | 400 | 422 |
| Missing permission | 404 (to hide existence) or 200 | 403 |
| Duplicate resource | 400 | 409 |

### 2. Use 201 for creation, 204 for empty success

```python
return {"user": user}, 201       # Created
return None, 204                  # Deleted, no body
```

### 3. Use 202 for async operations

When a request is accepted but processed later:

```python
return {"task_id": task_id}, 202
```

### 4. Include a meaningful error body

For error responses, include structured error details:

```python
return JSONResponse(
    {"error": {"message": "Product not found", "code": 404}},
    status_code=404,
)
```

### 5. Don't use 200 for errors

Even if you return an error message in the body, use the appropriate error status code so
clients and monitoring systems can react correctly.

## Summary

- UltraF lets you set status codes via **tuples**, **response classes**, **`HTTPException`**, and **automatic validation**
- **2xx** = success (200 OK, 201 Created, 202 Accepted, 204 No Content)
- **3xx** = redirection (301/302/307/308 via `redirect()`)
- **4xx** = client errors (400, 401, 403, 404, 405, 409, 422, 429)
- **5xx** = server errors (500, 502, 503, 504)
- Always use the **semantically correct** code for each situation
- Include a **structured error body** for error responses

See [Response Handling](response-handling.md) for response classes, [Exception Handling](exception-handling.md) for error handling, and [Validation](validation.md) for validation error behavior.
