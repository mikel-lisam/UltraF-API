# Routing

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Routing maps HTTP requests to endpoint functions. UltraF provides a decorator-based routing
system with path parameters, type converters, route groups, named routes, and versioning.

## Table of Contents

- [Basic Routes](#basic-routes)
- [Path Parameters](#path-parameters)
- [Type Converters](#type-converters)
- [Multiple Methods](#multiple-methods)
- [Route Groups](#route-groups)
- [Named Routes](#named-routes)
- [Route Versioning](#route-versioning)
- [Route Registration API](#route-registration-api)

## Basic Routes

Use the `@app` decorators to register routes. Each decorator maps an HTTP method and a path to
an endpoint function:

```python
from ultraf import Application, get, post, put, delete

app = Application(title="My API")

@app.get("/")
def index():
    return {"message": "Hello"}

@app.post("/items")
def create_item():
    return {"created": True}, 201

@app.put("/items/{item_id}")
def replace_item(item_id: int):
    return {"id": item_id, "replaced": True}

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    return {"deleted": item_id}
```

The available method decorators are: `get`, `post`, `put`, `patch`, `delete`, `options`, and `head`.

## Path Parameters

Path parameters are declared with `{name}` syntax. The parameter is passed to your endpoint
function as a keyword argument:

```python
@app.get("/users/{user_id}")
def get_user(user_id: str):
    return {"id": user_id}
```

Multiple parameters are supported:

```python
@app.get("/orgs/{org_id}/users/{user_id}")
def get_org_user(org_id: str, user_id: str):
    return {"org": org_id, "user": user_id}
```

## Type Converters

Converters validate and coerce path parameters to specific types. The syntax is `{name:converter}`:

```python
@app.get("/users/{user_id:int}")
def get_user(user_id: int):
    # user_id is already an int — no manual conversion needed
    return {"id": user_id, "doubled": user_id * 2}
```

If the value doesn't match the converter, the framework returns a **400 Bad Request** automatically.

### Available converters

| Converter | Python type | Example path |
| --- | --- | --- |
| `int` | `int` | `/users/{id:int}` |
| `str` | `str` | `/users/{name:str}` |
| `float` | `float` | `/items/{price:float}` |
| `path` | `str` (matches `/`) | `/files/{path:path}` |

The `path` converter is useful for capturing multi-segment paths:

```python
@app.get("/files/{file_path:path}")
def get_file(file_path: str):
    return {"file": file_path}
# /files/docs/readme.md → file_path = "docs/readme.md"
```

## Multiple Methods

You can register the same path for multiple HTTP methods using the `methods` parameter:

```python
@app.route("/items/{item_id}", methods=["GET", "PUT", "DELETE"])
def handle_item(item_id: int):
    # The actual method is available via the request
    return {"method": "handled", "id": item_id}
```

## Route Groups

`APIRouter` lets you organize routes into groups with a shared prefix, middleware, and
dependencies. This is essential for modular, maintainable applications:

```python
from ultraf.routing import APIRouter

# Create a router with a shared prefix
users_router = APIRouter(prefix="/api/users")

@users_router.get("")
def list_users():
    return [{"id": 1}, {"id": 2}]

@users_router.get("/{user_id:int}")
def get_user(user_id: int):
    return {"id": user_id}

@users_router.post("", status_code=201)
def create_user():
    return {"created": True}, 201

# Include the router in the application
app.include_router(users_router)
```

The router's prefix is prepended to every route, so the routes above become:
- `GET /api/users`
- `GET /api/users/{user_id}`
- `POST /api/users`

### Nested routers

Routers can be nested for complex APIs:

```python
admin_router = APIRouter(prefix="/admin", dependencies=[require_admin])
admin_router.include_router(users_router)
app.include_router(admin_router)
# → /admin/api/users
```

## Named Routes

Name your routes to generate URLs programmatically with `url_path_for`:

```python
@app.get("/users/{user_id:int}", name="get_user")
def get_user(user_id: int):
    return {"id": user_id}

# Reverse the route to build a URL
url = app.url_path_for("get_user", user_id=42)
# → "/users/42"
```

This is useful for building links in templates, redirects, and tests without hardcoding URLs.

## Route Versioning

Organize API versions with path prefixes and routers:

```python
v1 = APIRouter(prefix="/api/v1")
v2 = APIRouter(prefix="/api/v2")

@v1.get("/users")
def list_users_v1():
    return {"version": 1, "users": []}

@v2.get("/users")
def list_users_v2():
    return {"version": 2, "users": [], "pagination": True}

app.include_router(v1)
app.include_router(v2)
```

## Route Registration API

You can also register routes programmatically without decorators:

```python
# Direct registration
app.add_route("/health", health_check, methods=["GET"])

# Or using the router
app.router.add_route("/status", status_handler, methods=["GET"])
```

### Route configuration options

| Option | Description | Default |
| --- | --- | --- |
| `name` | Route name for URL reversal | Auto-generated |
| `status_code` | Default HTTP status code | `200` |
| `methods` | Allowed HTTP methods | `["GET"]` for `@get`, etc. |
| `dependencies` | Dependencies injected before the endpoint | `[]` |
| `include_in_schema` | Include in OpenAPI schema | `True` |

## Summary

- Use `@app.<method>` decorators for simple routes
- Use `{name:converter}` for typed path parameters
- Use `APIRouter` for modular route groups with shared prefixes
- Name routes for URL reversal with `url_path_for`
- Use router prefixes for API versioning

See [Request Handling](request-handling.md) for how to access path parameters and other request data in your endpoints.
