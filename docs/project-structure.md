# Project Structure

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

A well-organized UltraF project is easy to navigate, test, and deploy. This guide covers the
canonical project layout, the purpose of each directory and file, and conventions for scaling from
a small API to a large production application.

## Table of Contents

- [Overview](#overview)
- [Canonical Layout](#canonical-layout)
- [Directory Breakdown](#directory-breakdown)
- [Entry Point](#entry-point)
- [Application Package](#application-package)
- [Configuration](#configuration)
- [Tests](#tests)
- [Scaling Conventions](#scaling-conventions)

## Overview

UltraF projects follow a consistent structure that separates concerns: routes define the API surface,
models define data, services hold business logic, and configuration is externalized. The `ultraf
create` command scaffolds this structure, and the conventions below help keep projects maintainable
as they grow.

## Canonical Layout

```
my-app/
├── main.py                  # Entry point: app creation, registration, runner
├── app/                     # Application package
│   ├── __init__.py
│   ├── config.py            # Application configuration
│   ├── routes/              # Route handlers, grouped by domain
│   ├── models/              # Validation models and schemas
│   ├── services/            # Business logic
│   ├── middleware/          # Custom middleware
│   ├── database.py          # Database setup and engine
│   └── security.py          # Auth, permissions, security helpers
├── configs/                 # Configuration files (TOML, YAML)
├── migrations/              # SQL migration files
├── tests/                   # Test suite
├── requirements.txt         # Python dependencies
└── README.md
```

## Directory Breakdown

### `main.py` — Entry point

The single file that wires everything together: creates the app, registers routes, adds middleware,
and starts the server. It should stay small — most logic lives in the `app/` package.

```python
# main.py
from ultraf.app import UltraF
from app.routes.users import router as users_router
from app.routes.products import router as products_router

app = UltraF()

app.include_router(users_router)
app.include_router(products_router)

if __name__ == "__main__":
    app.run()
```

### `app/` — Application package

The main application code. Each subdirectory has a clear responsibility:

| Subdirectory | Purpose | Typical contents |
| --- | --- | --- |
| `routes/` | HTTP endpoint handlers | Route modules grouped by domain (users, products, etc.) |
| `models/` | Data models and schemas | Validation models (`UserCreate`, `PostResponse`) |
| `services/` | Business logic | Data access, computation, external API calls |
| `middleware/` | Custom middleware | Request/response processing pipelines |
| `database.py` | Database engine and schema | Engine creation, migrations setup |
| `config.py` | Application configuration | Settings, profiles, configuration loading |
| `security.py` | Security helpers | JWT, permissions, auth dependencies |

### `configs/` — Configuration files

Externalized configuration in TOML or YAML format. Separate files per concern:

```
configs/
├── app.toml         # Application settings
├── logging.toml     # Logging configuration
└── database.toml    # Database settings
```

### `migrations/` — Database migrations

Versioned SQL files that evolve the database schema over time:

```
migrations/
├── 001_create_users.sql
├── 002_add_user_indexes.sql
└── 003_create_posts.sql
```

Apply them with `ultraf database migrate main:app --directory migrations`. See
[Migrations](migrations.md) for details.

### `tests/` — Test suite

Tests mirror the structure of the application:

```
tests/
├── __init__.py
├── conftest.py          # Shared fixtures
├── test_users.py        # User route tests
├── test_products.py     # Product route tests
└── test_security.py     # Auth/permission tests
```

## Entry Point

The entry point is the seam between your application and the runtime. It should:

1. **Create the app**
2. **Register route groups**
3. **Add middleware**
4. **Configure settings**
5. **Start the server** (when run directly)

```python
# main.py
from ultraf.app import UltraF
from ultraf.middleware.cors import CORSMiddleware

from app.routes.users import router as users_router
from app.routes.products import router as products_router

app = UltraF(title="My API", version="1.0.0")

# Middleware
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Routes
app.include_router(users_router)
app.include_router(products_router)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
```

The app object is importable for the CLI (`ultraf run main:app`), the test client
(`TestClient(app)`), and the Studio.

## Application Package

### Routes

Organize routes by domain. Each domain gets its own module with a `Router`:

```python
# app/routes/users.py
from ultraf.routing import Router
from ultraf.dependencies import inject

router = Router(prefix="/users", tags=["Users"])

@router.get("/")
async def list_users():
    return {"users": get_users()}

@router.post("/")
async def create_user(data: CreateUser):
    return create_user(data), 201
```

### Models

Models define the data shape — both for validation (incoming) and serialization (outgoing):

```python
# app/models/user.py
from ultraf.validation.models import Model, Field

class UserCreate(Model):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(pattern=r"^[\w\.]+@[\w\.]+\.\w+$")

class UserResponse(Model):
    id: int
    name: str
    email: str
```

### Services

Services hold business logic separate from the HTTP layer:

```python
# app/services/user_service.py
from app.models.user import UserCreate, UserResponse

def create_user(data: UserCreate) -> UserResponse:
    user = store_user(data)
    return UserResponse(id=user.id, name=user.name, email=user.email)

def get_users() -> list[UserResponse]:
    return [UserResponse(**row) for row in query_users()]
```

### Middleware

Custom middleware lives in the `middleware/` directory:

```python
# app/middleware/timing.py
from ultraf.middleware.base import BaseHTTPMiddleware

class TimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        import time
        start = time.time()
        response = await call_next(request)
        response.header("X-Response-Time", f"{time.time() - start:.4f}s")
        return response
```

## Configuration

Keep configuration out of code. Use TOML files in `configs/` and load them at startup:

```python
# app/config.py
from ultraf.config import Settings

settings = Settings.from_file("configs/app.toml")
```

See [Configuration](configuration.md) for the full settings system, profiles, and environment variable
overrides.

## Tests

Mirror the app structure. Use shared fixtures in `conftest.py`:

```python
# tests/conftest.py
import pytest
from ultraf.testing import TestClient
from main import app

@pytest.fixture
def client():
    return TestClient(app)
```

```python
# tests/test_users.py
def test_list_users(client):
    response = client.get("/users")
    assert response.status_code == 200
    assert "users" in response.json()
```

See [Testing](testing.md) for the full testing guide.

## Scaling Conventions

### Small projects (single app)

- Keep routes, models, and services in the `app/` package
- One `main.py` entry point
- Flat `tests/` directory

### Medium projects (multiple domains)

- One route module per domain: `routes/users.py`, `routes/products.py`
- Shared models in `models/`, shared services in `services/`
- Domain-specific tests: `tests/test_users.py`, `tests/test_products.py`

### Large projects (multiple services)

- Split into separate UltraF apps per service
- Shared libraries for models, clients, and utilities
- Separate deployment configurations per service
- Per-service test suites with integration tests

## Summary

- **`main.py`** wires the app together: create, register, middleware, run
- **`app/routes/`** holds endpoint handlers grouped by domain
- **`app/models/`** holds validation and response models
- **`app/services/`** holds business logic, separate from HTTP
- **`configs/`** holds externalized configuration files
- **`migrations/`** holds versioned SQL schema files
- **`tests/`** mirrors the application structure
- Scale by splitting routes by domain and, eventually, by service

See [Getting Started](getting-started.md) for the architecture overview, [Configuration](configuration.md) for settings, [Routing](routing.md) for route organization, and [Testing](testing.md) for the test suite.
