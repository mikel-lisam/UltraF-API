# Dependency Injection

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Dependency injection (DI) is the backbone of clean, testable UltraF applications. It lets you
declare the dependencies your endpoints need, and the framework resolves and injects them
automatically — keeping your handlers focused on business logic, not wiring.

## Table of Contents

- [What is Dependency Injection?](#what-is-dependency-injection)
- [The `inject` Decorator](#the-inject-decorator)
- [Function-Based Dependencies](#function-based-dependencies)
- [Class-Based Dependencies](#class-based-dependencies)
- [Scopes](#scopes)
- [Overrides](#overrides)
- [Cleanup Handlers](#cleanup-handlers)
- [Dependency Graphs](#dependency-graphs)
- [Testing with Dependencies](#testing-with-dependencies)

## What is Dependency Injection?

Instead of manually creating objects inside your endpoint, you declare what you need as a
parameter, and UltraF resolves it:

```python
# Without DI — manual wiring
@app.get("/users")
async def list_users():
    db = Database("sqlite:///app.db")
    users = db.query("SELECT * FROM users")
    return users

# With DI — the framework provides the database
from ultraf.dependencies import inject

@app.get("/users")
async def list_users(db: Database = inject()):
    users = db.query("SELECT * FROM users")
    return users
```

DI makes your code:
- **Testable** — swap dependencies in tests without touching handlers
- **Decoupled** — handlers don't know how dependencies are created
- **Consistent** — the same dependency instance is shared per scope

## The `inject` Decorator

Use `inject()` as a default value on a parameter to mark it for injection:

```python
from ultraf.dependencies import inject
from ultraf.requests import Request

@app.get("/hello")
async def hello(request: Request = inject()):
    return {"path": request.path}
```

The framework inspects the parameter's type and resolves the appropriate dependency from the
dependency registry.

## Function-Based Dependencies

The most common pattern is a **provider function** that creates the dependency:

```python
from dataclasses import dataclass
from ultraf.dependencies import inject

@dataclass
class Database:
    url: str

def get_db() -> Database:
    return Database(url="sqlite:///app.db")

@app.get("/users")
async def list_users(db: Database = inject(get_db)):
    return {"users": db.url}
```

`inject(get_db)` tells UltraF to call `get_db()` and inject the result. The dependency is cached
per request scope, so `get_db()` is called once per request and the same instance is shared.

### Dependencies that depend on the request

If your dependency needs the request, include the request as a parameter:

```python
def get_user_id(request: Request = inject()) -> str:
    token = request.header("authorization")
    return verify_token(token)

@app.get("/profile")
async def profile(user_id: str = inject(get_user_id)):
    return {"user_id": user_id}
```

## Class-Based Dependencies

For larger dependencies, define them as classes:

```python
class AuthService:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key

    def verify(self, token: str) -> dict:
        # token verification logic
        return {"user_id": 1}

def get_auth_service() -> AuthService:
    return AuthService(secret_key="super-secret")

@app.get("/secure")
async def secure(auth: AuthService = inject(get_auth_service)):
    user = auth.verify("some-token")
    return {"user": user}
```

## Scopes

Dependencies are resolved within **scopes** that control their lifecycle and caching:

| Scope | Lifetime | Use for |
| --- | --- | --- |
| **request** | One request | Database connections, request-scoped state |
| **app** | Application lifetime | Shared services, configuration |
| **transient** | Every injection | Stateless utilities |

By default, dependencies are **request-scoped** — the same instance is shared across all
dependencies within a single request but a new instance is created for each new request.

```python
from ultraf.dependencies.scopes import app_scope

@app_scope
def get_config() -> Config:
    # Called once at application startup, shared across all requests
    return Config.load()
```

## Overrides

Override dependencies for testing or alternative configurations:

```python
# Override in the application
app.dependency_overrides[get_db] = lambda: Database(url="sqlite:///test.db")

# Or for a specific dependency
app.dependency_overrides[get_auth_service] = lambda: AuthService(secret_key="test-key")
```

Overrides are active for the lifetime of the application (or until cleared). This is the primary
mechanism for [testing](testing.md) — swap real dependencies for fakes without changing handler code.

```python
# Clear overrides after tests
app.dependency_overrides.clear()
```

## Cleanup Handlers

Some dependencies need cleanup after the request (closing connections, releasing resources):

```python
from ultraf.dependencies.cleanup import cleanup

@cleanup
def close_db(db: Database = inject()):
    db.close()

# Register the cleanup handler on the application
app.add_cleanup(close_db)
```

Cleanup handlers run after the response is sent, in reverse order of registration. This ensures
connections are closed, locks are released, and resources are freed properly.

## Dependency Graphs

Dependencies can depend on other dependencies, forming a graph:

```python
def get_connection() -> Connection:
    return Connection("sqlite:///app.db")

def get_user_repo(conn: Connection = inject(get_connection)) -> UserRepository:
    return UserRepository(conn)

def get_auth_service(repo: UserRepository = inject(get_user_repo)) -> AuthService:
    return AuthService(repo)

@app.get("/profile")
async def profile(auth: AuthService = inject(get_auth_service)):
    # auth depends on repo, which depends on conn — all resolved automatically
    return {"profile": auth.get_profile()}
```

UltraF resolves the full graph, calling each provider function and caching the result per scope.
Circular dependencies are detected and raise an error at startup.

## Testing with Dependencies

Dependency injection makes testing straightforward — override dependencies with fakes:

```python
import pytest
from ultraf.testing import TestClient

class FakeDatabase:
    def query(self, sql):
        return [{"id": 1, "name": "Test User"}]

def test_list_users():
    app = Application()
    app.dependency_overrides[get_db] = lambda: FakeDatabase()

    # Register the route (same as in production)
    @app.get("/users")
    async def list_users(db: Database = inject(get_db)):
        return {"users": db.query("SELECT * FROM users")}

    client = TestClient(app)
    response = client.get("/users")
    assert response.status_code == 200
    assert response.json()["users"][0]["name"] == "Test User"
```

The handler code is identical to production — only the dependency provider is swapped.

## Summary

- Use `inject()` to declare dependencies on endpoint parameters
- Provide dependencies via provider functions (`inject(get_db)`)
- Dependencies are cached per scope (request by default, app for shared services)
- Override dependencies with `app.dependency_overrides` for testing
- Use cleanup handlers for resource management
- Dependencies can form graphs — the framework resolves them automatically

See [Request Handling](request-handling.md) for injecting the `Request` object, and [Testing](testing.md) for the full testing workflow.
