# Authorization

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Authorization determines **what** an authenticated user can do. While [authentication](authentication.md)
verifies *who* the caller is, authorization checks *what* they're allowed to access. UltraF provides
a permission-based authorization system with scopes and dependency-based enforcement.

## Table of Contents

- [Authorization Overview](#authorization-overview)
- [Permissions](#permissions)
- [Require Permission](#require-permission)
- [Scopes](#scopes)
- [Role-Based Access Control](#role-based-access-control)
- [Custom Authorization](#custom-authorization)
- [Testing Authorization](#testing-authorization)

## Authorization Overview

Authorization in UltraF works through **permission checks** that run after authentication:

```
Request → Authentication (who?) → Authorization (what?) → Endpoint
```

A request passes authorization only if the authenticated user has the required permission. If not,
the framework returns **403 Forbidden**.

## Permissions

Permissions are string identifiers that represent specific actions or resources:

```python
# Define permissions
PERMISSION_READ_USERS = "users:read"
PERMISSION_WRITE_USERS = "users:write"
PERMISSION_DELETE_USERS = "users:delete"
PERMISSION_READ_POSTS = "posts:read"
PERMISSION_ADMIN = "admin"
```

A common naming convention is `{resource}:{action}`:

| Permission | Meaning |
| --- | --- |
| `users:read` | Read user data |
| `users:write` | Create or update users |
| `users:delete` | Delete users |
| `posts:read` | Read posts |
| `admin` | Full administrative access |

## Require Permission

Use `require_permission` as a dependency to protect endpoints:

```python
from ultraf.security.permissions import require_permission

# Single permission
@app.delete("/users/{user_id}", dependencies=[require_permission("users:delete")])
async def delete_user(user_id: int):
    return {"deleted": user_id}

# Multiple permissions (all required)
@app.put("/users/{user_id}", dependencies=[require_permission("users:write", "users:delete")])
async def admin_update(user_id: int):
    return {"updated": user_id}
```

The `require_permission` dependency:

1. Reads the authenticated user from `request.state.user`
2. Checks if the user has the required permission
3. Returns **403 Forbidden** if the permission is missing
4. Otherwise allows the request through

### Checking permissions manually

```python
from ultraf.security.permissions import has_permission

@app.delete("/users/{user_id}")
async def delete_user(user_id: int, request: Request = inject()):
    user = request.state.user
    if not has_permission(user, "users:delete"):
        return JSONResponse({"error": "Forbidden"}, status_code=403)
    return {"deleted": user_id}
```

## Scopes

Scopes are broader capability groups that can contain multiple permissions. A scope represents a
set of related actions:

```python
from ultraf.security.permissions import Scope, require_scope

# Define scopes
admin_scope = Scope(
    name="admin",
    permissions=["users:read", "users:write", "users:delete", "posts:read", "posts:write"],
)

user_scope = Scope(
    name="user",
    permissions=["users:read", "posts:read", "posts:write"],
)

# Use a scope to protect an endpoint
@app.get("/admin/stats", dependencies=[require_scope("admin")])
async def admin_stats():
    return {"stats": compute_stats()}
```

### Scope membership

Users can be assigned scopes:

```python
# Assign scopes to a user
user = User(
    id=1,
    username="alice",
    scopes=["admin"],
    permissions=["users:read", "users:write", "users:delete"],
)
```

## Role-Based Access Control

For applications with role hierarchies, define roles that map to permission sets:

```python
from dataclasses import dataclass, field

@dataclass
class Role:
    name: str
    permissions: list[str] = field(default_factory=list)

# Define roles
ROLES = {
    "admin": Role("admin", ["users:read", "users:write", "users:delete", "posts:read", "posts:write"]),
    "editor": Role("editor", ["posts:read", "posts:write"]),
    "viewer": Role("viewer", ["posts:read"]),
}

def get_role_permissions(role_name: str) -> list[str]:
    role = ROLES.get(role_name)
    return role.permissions if role else []
```

### Using roles in endpoints

```python
@app.get("/posts", dependencies=[require_permission("posts:read")])
async def list_posts():
    return {"posts": get_posts()}

@app.post("/posts", dependencies=[require_permission("posts:write")])
async def create_post(request):
    data = await request.json()
    return {"created": create_post(data)}, 201

@app.delete("/posts/{post_id}", dependencies=[require_permission("posts:write")])
async def delete_post(post_id: int):
    return {"deleted": post_id}
```

## Custom Authorization

For complex authorization logic, create a custom authorization function:

```python
from ultraf.dependencies import inject

def require_owner_or_admin(resource_id: str, request: Request = inject()):
    user = request.state.user

    # Admins can access anything
    if "admin" in user.get("permissions", []):
        return

    # Owners can access their own resources
    if user["id"] == resource_id or user.get("resource_owner") == resource_id:
        return

    # Not authorized
    from ultraf.responses import JSONResponse
    return JSONResponse({"error": "Forbidden"}, status_code=403)

@app.delete("/posts/{post_id}", dependencies=[lambda: require_owner_or_admin(post_id)])
async def delete_post(post_id: int):
    return {"deleted": post_id}
```

### Resource-level authorization

```python
def require_resource_access(resource_type: str, resource_id: str, request: Request = inject()):
    user = request.state.user
    permission = f"{resource_type}:access"

    if not has_permission(user, permission):
        return JSONResponse({"error": "Forbidden"}, status_code=403)

    # Additional resource-specific checks
    if not can_access_resource(user, resource_id):
        return JSONResponse({"error": "Forbidden"}, status_code=403)

@app.get("/documents/{doc_id}", dependencies=[require_resource_access("documents", "{doc_id}")])
async def get_document(doc_id: int):
    return get_document(doc_id)
```

## Testing Authorization

Authorization is straightforward to test with the test client:

```python
def test_delete_user_requires_permission(app):
    # Override the auth middleware to set a user without the delete permission
    app.dependency_overrides[get_current_user] = lambda: {
        "id": 1, "permissions": ["users:read"],  # No delete permission
    }

    client = TestClient(app)
    response = client.delete("/users/1")
    assert response.status_code == 403

def test_admin_can_delete(app):
    app.dependency_overrides[get_current_user] = lambda: {
        "id": 1, "permissions": ["users:delete"],
    }

    client = TestClient(app)
    response = client.delete("/users/1")
    assert response.status_code == 200
```

## Summary

- Authorization checks **what** an authenticated user can do, after authentication
- Define permissions with the `{resource}:{action}` convention
- Protect endpoints with `require_permission(...)` as a dependency
- Use scopes to group related permissions
- Implement role-based access control for role hierarchies
- Create custom authorization functions for complex logic
- Test authorization by overriding the auth dependency with different permission sets

See [Authentication](authentication.md) for verifying identity, and [Security](security.md) for the full security overview.
