# Quickstart

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Get a running UltraF application in under five minutes. This guide takes you from an empty
directory to a fully functional API with routing, request handling, responses, validation, and
dependency injection — the core building blocks of every UltraF app.

> [!IMPORTANT]
> **Beta testing mode.** UltraF is currently in **beta**. The API is feature-complete and stable
> for day-to-day use, but may undergo breaking changes as the framework matures toward a stable
> release.

## Table of Contents

- [What You'll Build](#what-youll-build)
- [1. Create a Project](#1-create-a-project)
- [2. Define Routes](#2-define-routes)
- [3. Handle Requests](#3-handle-requests)
- [4. Validate Input](#4-validate-input)
- [5. Use Dependency Injection](#5-use-dependency-injection)
- [6. Run the Server](#6-run-the-server)
- [7. Test the API](#7-test-the-api)
- [8. Open Studio](#8-open-studio)
- [Next Steps](#next-steps)

## What You'll Build

A small **task management API** with:

- A list endpoint that returns tasks
- A create endpoint that validates input
- A delete endpoint using path parameters
- Dependency injection for the data store

## 1. Create a Project

```bash
ultraf create my-app
cd my-app
pip install -r requirements.txt
```

This scaffolds a project with a `main.py` entry point and the standard app structure.

## 2. Define Routes

Open `main.py` and define your routes with decorators:

```python
from ultraf.app import UltraF

app = UltraF()

@app.get("/")
async def root():
    return {"message": "Welcome to UltraF"}

@app.get("/tasks")
async def list_tasks():
    return {"tasks": get_tasks()}
```

## 3. Handle Requests

Read data from the request using the `Request` object:

```python
from ultraf.requests import Request
from ultraf.dependencies import inject

@app.post("/tasks")
async def create_task(request: Request = inject()):
    body = await request.json()
    task = {
        "id": next_id(),
        "title": body["title"],
        "completed": False,
    }
    save_task(task)
    return task, 201
```

## 4. Validate Input

Use a validation model for automatic validation and clear error messages:

```python
from ultraf.validation.models import Model, Field

class CreateTask(Model):
    title: str = Field(min_length=1, max_length=200)
    priority: str = Field(pattern="^(low|medium|high)$")

@app.post("/tasks")
async def create_task(data: CreateTask):
    task = {
        "id": next_id(),
        "title": data.title,
        "priority": data.priority,
        "completed": False,
    }
    save_task(task)
    return task, 201
```

Invalid input automatically returns **422** with a detailed error response.

## 5. Use Dependency Injection

Inject a data store as a dependency so it can be swapped in tests:

```python
from ultraf.dependencies import inject, Dependency

tasks_store = []

def get_task_store():
    return tasks_store

@app.get("/tasks")
async def list_tasks(store: list = inject(get_task_store)):
    return {"tasks": store}

@app.post("/tasks")
async def create_task(data: CreateTask, store: list = inject(get_task_store)):
    task = {"id": next_id(), "title": data.title, "priority": data.priority, "completed": False}
    store.append(task)
    return task, 201
```

## 6. Run the Server

Start the development server:

```bash
ultraf dev
```

The server starts on `http://localhost:8000` with auto-reload enabled.

## 7. Test the API

### List tasks

```bash
curl http://localhost:8000/tasks
```

```json
{"tasks": []}
```

### Create a task

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Build an app", "priority": "high"}'
```

```json
{"id": 1, "title": "Build an app", "priority": "high", "completed": false}
```

### Invalid input

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "", "priority": "urgent"}'
```

```json
{
  "error": {
    "message": "Validation failed",
    "type": "ValidationError",
    "code": 422,
    "details": [
      {"field": "title", "message": "Ensure this field has at least 1 characters"},
      {"field": "priority", "message": "String should match pattern ^(low|medium|high)$"}
    ]
  }
}
```

### Delete a task

```bash
curl -X DELETE http://localhost:8000/tasks/1
```

```json
{"deleted": 1}
```

## 8. Open Studio

While the server runs, launch the built-in Studio at **http://localhost:8000/studio** to:

- **Explore** your API — see every route, method, and parameter
- **Test** endpoints interactively with the API Client
- **Organize** requests into collections
- **View** logs and system health in the Observatory

See [Studio](studio.md) for the full guide.

## Next Steps

| Topic | Guide |
| --- | --- |
| Deeper routing (groups, versioning, converters) | [Routing](routing.md) |
| Full request/response API | [Request Handling](request-handling.md), [Response Handling](response-handling.md) |
| Validation in depth | [Validation](validation.md) |
| Dependency injection patterns | [Dependency Injection](dependency-injection.md) |
| Databases | [Database](database.md) |
| Authentication | [Authentication](authentication.md) |
| Testing | [Testing](testing.md) |
| Deployment | [Deployment](deployment.md) |

## Summary

In five minutes you've built a working UltraF API with routing, request handling, validation,
dependency injection, and the Studio. The core pattern is: **define routes with decorators, read
the request, validate input with models, inject dependencies, return a response**. Everything else
in UltraF builds on these same primitives.
