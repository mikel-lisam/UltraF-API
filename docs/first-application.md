# First Application

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Build a complete, production-shaped UltraF application from scratch — a **blog API** with CRUD
endpoints, validation, a database, authentication, and tests. This guide walks through every step
so you understand how the pieces fit together in a real project.

## Table of Contents

- [The Application](#the-application)
- [1. Project Setup](#1-project-setup)
- [2. Define the Data Model](#2-define-the-data-model)
- [3. Set Up the Database](#3-set-up-the-database)
- [4. Create the Routes](#4-create-the-routes)
- [5. Add Validation](#5-add-validation)
- [6. Add Authentication](#6-add-authentication)
- [7. Organize with Route Groups](#7-organize-with-route-groups)
- [8. Add Middleware](#8-add-middleware)
- [9. Write Tests](#9-write-tests)
- [10. Run and Verify](#10-run-and-verify)
- [Project Recap](#project-recap)

## The Application

A **blog API** that lets users:

- List and retrieve blog posts
- Create, update, and delete posts
- Authenticate with a JWT token
- Protect write operations with authorization

## 1. Project Setup

Create the project:

```bash
ultraf create blog-api
cd blog-api
pip install -r requirements.txt
```

The scaffolded structure:

```
blog-api/
├── main.py
├── app/
│   ├── routes/
│   ├── models/
│   └── services/
├── configs/
└── tests/
```

## 2. Define the Data Model

Define the blog post schema using UltraF's validation models:

```python
# app/models/post.py
from datetime import datetime
from ultraf.validation.models import Model, Field

class PostBase(Model):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)

class PostCreate(PostBase):
    author: str = Field(min_length=1)

class PostUpdate(Model):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = Field(default=None, min_length=1)

class PostResponse(PostBase):
    id: int
    author: str
    created_at: datetime

class PostOut(PostResponse):
    class Config:
        from_attributes = True
```

## 3. Set Up the Database

Configure a SQLite database and define the schema:

```python
# app/database.py
from ultraf.database import Database, Query

# Create a SQLite database
db = Database("sqlite:///./blog.db")

# Schema
db.execute("""
    CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        author TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    )
""")
```

### Database dependency

```python
def get_db():
    return db
```

## 4. Create the Routes

Create the CRUD endpoints for posts:

```python
# app/routes/posts.py
from ultraf.dependencies import inject
from ultraf.responses import JSONResponse
from ultraf.database import Query

router = Router(prefix="/posts", tags=["Posts"])

@router.get("/")
async def list_posts(db: Database = inject(get_db)):
    rows = db.query("SELECT id, title, author, created_at FROM posts ORDER BY created_at DESC")
    return {"posts": rows}

@router.get("/{post_id}")
async def get_post(post_id: int, db: Database = inject(get_db)):
    row = db.query("SELECT * FROM posts WHERE id = ?", [post_id])
    if not row:
        return JSONResponse({"error": {"message": "Post not found", "code": 404}}, status_code=404)
    return {"post": row}

@router.post("/", status_code=201)
async def create_post(data: PostCreate, db: Database = inject(get_db)):
    cursor = db.execute(
        "INSERT INTO posts (title, content, author) VALUES (?, ?, ?)",
        [data.title, data.content, data.author],
    )
    post_id = cursor.lastrowid
    return {"id": post_id, "title": data.title, "author": data.author}, 201

@router.put("/{post_id}")
async def update_post(post_id: int, data: PostUpdate, db: Database = inject(get_db)):
    existing = db.query("SELECT * FROM posts WHERE id = ?", [post_id])
    if not existing:
        return JSONResponse({"error": {"message": "Post not found", "code": 404}}, status_code=404)

    updates = data.model_dump(exclude_unset=True)
    fields = ", ".join(f"{k} = ?" for k in updates)
    db.execute(f"UPDATE posts SET {fields} WHERE id = ?", [*updates.values(), post_id])
    return {"updated": post_id}

@router.delete("/{post_id}")
async def delete_post(post_id: int, db: Database = inject(get_db)):
    result = db.execute("DELETE FROM posts WHERE id = ?", [post_id])
    if result.rowcount == 0:
        return JSONResponse({"error": {"message": "Post not found", "code": 404}}, status_code=404)
    return {"deleted": post_id}
```

## 5. Add Validation

Validation is handled by the models — `PostCreate` validates `title`, `content`, and `author`.
If validation fails, UltraF returns **422** automatically:

```python
@router.post("/", status_code=201)
async def create_post(data: PostCreate, db: Database = inject(get_db)):
    # `data` is already validated; invalid input never reaches this line
    ...
```

## 6. Add Authentication

Add JWT authentication to protect write operations:

```python
# app/security/auth.py
from ultraf.security.jwt import create_access_token, decode_access_token
from ultraf.dependencies import inject
from ultraf.exceptions import HTTPException
from ultraf.requests import Request

def get_current_user(request: Request = inject()):
    token = request.header("authorization", default="")
    if not token.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")

    token = token[7:]
    try:
        return decode_access_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

def require_write_permission(user=inject(get_current_user)):
    """Only authenticated users can write."""
    return user
```

### Apply authentication to write routes

```python
# app/routes/posts.py
from app.security.auth import require_write_permission

@router.post("/", status_code=201, dependencies=[require_write_permission])
async def create_post(data: PostCreate, db: Database = inject(get_db)):
    ...

@router.put("/{post_id}", dependencies=[require_write_permission])
async def update_post(post_id: int, data: PostUpdate, db: Database = inject(get_db)):
    ...

@router.delete("/{post_id}", dependencies=[require_write_permission])
async def delete_post(post_id: int, db: Database = inject(get_db)):
    ...
```

### Authentication endpoint

```python
# app/routes/auth.py
from ultraf.security.jwt import create_access_token

router = Router(prefix="/auth", tags=["Auth"])

@router.post("/login")
async def login(username: str, password: str):
    user = authenticate(username, password)
    if not user:
        from ultraf.exceptions import HTTPException
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user["id"], "username": user["username"]})
    return {"access_token": token, "token_type": "bearer"}
```

## 7. Organize with Route Groups

Group routes and register them on the app:

```python
# main.py
from ultraf.app import UltraF
from ultraf.routing import Router
from app.routes.posts import router as posts_router
from app.routes.auth import router as auth_router

app = UltraF()

# Register route groups
app.include_router(posts_router)
app.include_router(auth_router)

if __name__ == "__main__":
    app.run()
```

## 8. Add Middleware

Add CORS and security headers middleware:

```python
# main.py
from ultraf.middleware.cors import CORSMiddleware
from ultraf.middleware.security_headers import SecurityHeadersMiddleware

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 9. Write Tests

```python
# tests/test_posts.py
from ultraf.testing import TestClient
from main import app

client = TestClient(app)

def test_list_posts():
    response = client.get("/posts")
    assert response.status_code == 200
    assert "posts" in response.json()

def test_create_post_requires_auth():
    response = client.post("/posts", json={"title": "Hello", "content": "World", "author": "Alice"})
    assert response.status_code == 401  # No auth token

def test_create_post_validates_input():
    # Bypass auth by overriding the dependency
    app.dependency_overrides[require_write_permission] = lambda: {"id": 1}
    response = client.post("/posts", json={"title": "", "content": "", "author": ""})
    assert response.status_code == 422  # Validation error
    app.dependency_overrides.clear()
```

Run the tests:

```bash
ultraf test
```

## 10. Run and Verify

Start the server:

```bash
ultraf dev
```

### Create a post (with auth)

```bash
# First, login to get a token
curl -X POST http://localhost:8000/auth/login \
  -d "username=alice&password=secret"

# Then create a post with the token
curl -X POST http://localhost:8000/posts \
  -H "Authorization: Bearer <your-token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "My First Post", "content": "Hello World", "author": "alice"}'
```

### List posts

```bash
curl http://localhost:8000/posts
```

### Open Studio

Visit **http://localhost:8000/studio** to explore the API, test endpoints, and inspect responses.

## Project Recap

Here's the complete application structure:

```
blog-api/
├── main.py                        # App creation, route registration, middleware
├── app/
│   ├── database.py               # Database setup and schema
│   ├── models/
│   │   └── post.py               # Post models (create, update, response)
│   ├── routes/
│   │   ├── posts.py              # Post CRUD endpoints
│   │   └── auth.py               # Login endpoint
│   └── security/
│       └── auth.py               # JWT auth, current user, permission checks
├── configs/
├── tests/
│   └── test_posts.py             # API tests
└── requirements.txt
```

### What you learned

| Concept | Where it's used |
| --- | --- |
| **Routing & groups** | `posts_router`, `auth_router` registered on the app |
| **Request handling** | Reading JSON bodies, path params |
| **Validation** | `PostCreate`, `PostUpdate` models |
| **Dependency injection** | `db = inject(get_db)` for the database |
| **Responses** | `JSONResponse` for errors, tuples for success |
| **Authentication** | JWT token creation and verification |
| **Authorization** | `require_write_permission` dependency |
| **Middleware** | CORS and security headers |
| **Testing** | `TestClient` with dependency overrides |

## Summary

You've built a complete blog API with CRUD operations, validation, a database, JWT authentication,
authorization, middleware, route groups, and tests. This covers the core patterns of UltraF:
**models for data, dependencies for injection, decorators for routes, and middleware for
cross-cutting concerns**. Every production UltraF application is built from these same primitives.

See [Getting Started](getting-started.md) for the architecture overview, [Routing](routing.md) for advanced routing, [Authentication](authentication.md) for more auth patterns, [Database](database.md) for database details, and [Testing](testing.md) for comprehensive testing strategies.
