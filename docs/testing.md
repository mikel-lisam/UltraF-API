# Testing

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

UltraF provides a comprehensive testing toolkit: a test client for making requests against your
application, fixtures for setting up test databases and clients, mocking utilities, WebSocket
testing, and assertion helpers. This guide covers the full testing workflow.

## Table of Contents

- [Testing Overview](#testing-overview)
- [The Test Client](#the-test-client)
- [Writing Tests](#writing-tests)
- [Testing Endpoints](#testing-endpoints)
- [Testing with Dependency Injection](#testing-with-dependency-injection)
- [Test Fixtures](#test-fixtures)
- [Mocking](#mocking)
- [WebSocket Testing](#websocket-testing)
- [Database Testing](#database-testing)
- [Test Configuration](#test-configuration)

## Testing Overview

The UltraF testing toolkit includes:

| Component | Purpose |
| --- | --- |
| **TestClient** | Make requests against an Application in-process |
| **AsyncClient** | Async test client for async endpoints |
| **Fixtures** | Pre-configured test databases, clients, and applications |
| **Mocking** | Replace dependencies with fakes |
| **WebSocket testing** | Test WebSocket endpoints |
| **Assertions** | Typed assertion helpers |

UltraF uses `pytest` as the test runner. Tests live in the `tests/` directory.

## The Test Client

The `TestClient` wraps your application and makes in-process HTTP requests without a real server:

```python
from ultraf.testing.client import TestClient
from ultraf import Application, get

app = Application()

@app.get("/hello")
def hello():
    return {"message": "Hello"}

# Use the test client
client = TestClient(app)
response = client.get("/hello")
assert response.status_code == 200
assert response.json() == {"message": "Hello"}
```

The `TestClient` supports all HTTP methods:

```python
client.get("/items")
client.post("/items", json={"name": "Alice"})
client.put("/items/1", json={"name": "Updated"})
client.patch("/items/1", json={"name": "Patched"})
client.delete("/items/1")
client.head("/items")
client.options("/items")
```

## Writing Tests

### Basic test structure

```python
# tests/test_hello.py
import pytest
from ultraf import Application, get
from ultraf.testing.client import TestClient

@pytest.fixture
def app():
    app = Application()

    @app.get("/hello")
    def hello():
        return {"message": "Hello"}

    return app

@pytest.fixture
def client(app):
    return TestClient(app)

def test_hello(client):
    response = client.get("/hello")
    assert response.status_code == 200
    assert response.json()["message"] == "Hello"
```

### Async tests

For async endpoints, use the `AsyncClient`:

```python
import pytest
from ultraf.testing.async_client import AsyncClient

@pytest.mark.asyncio
async def test_async_endpoint(app):
    async with AsyncClient(app) as client:
        response = await client.get("/async-hello")
        assert response.status_code == 200
```

## Testing Endpoints

### Testing path parameters

```python
@app.get("/users/{user_id:int}")
def get_user(user_id: int):
    return {"id": user_id}

def test_get_user(client):
    response = client.get("/users/42")
    assert response.status_code == 200
    assert response.json()["id"] == 42
```

### Testing request bodies

```python
@app.post("/users")
async def create_user(request):
    data = await request.json()
    return {"created": data}, 201

def test_create_user(client):
    response = client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    assert response.status_code == 201
    assert response.json()["created"]["name"] == "Alice"
```

### Testing query parameters

```python
@app.get("/search")
async def search(request):
    term = request.query.get("q", "")
    return {"term": term}

def test_search(client):
    response = client.get("/search?q=ultraF")
    assert response.json()["term"] == "ultraF"
```

### Testing status codes

```python
@app.get("/not-found")
def not_found():
    return {"error": "Not found"}, 404

def test_not_found(client):
    response = client.get("/not-found")
    assert response.status_code == 404
    assert "error" in response.json()
```

### Testing headers

```python
@app.get("/secure")
async def secure(request):
    if not request.header("authorization"):
        return {"error": "Unauthorized"}, 401
    return {"ok": True}

def test_secure_requires_auth(client):
    response = client.get("/secure")
    assert response.status_code == 401

    response = client.get("/secure", headers={"authorization": "Bearer token"})
    assert response.status_code == 200
```

## Testing with Dependency Injection

The key advantage of UltraF's dependency injection is that you can **override dependencies** in
tests without changing handler code:

```python
# Production dependency
def get_db():
    return Database("sqlite:///production.db")

# Test dependency — a fake
class FakeDatabase:
    def query(self, sql):
        return [{"id": 1, "name": "Test User"}]

def test_list_users(app):
    # Override the dependency
    app.dependency_overrides[get_db] = lambda: FakeDatabase()

    @app.get("/users")
    async def list_users(db=inject(get_db)):
        return {"users": db.query("SELECT * FROM users")}

    client = TestClient(app)
    response = client.get("/users")
    assert response.json()["users"][0]["name"] == "Test User"
```

The handler code is identical to production — only the dependency provider is swapped.

### Cleaning up overrides

```python
@pytest.fixture(autouse=True)
def clean_overrides():
    yield
    app.dependency_overrides.clear()
```

## Test Fixtures

UltraF provides pre-built fixtures for common test scenarios:

### Application fixture

```python
from tests.fixtures.applications import application_fixture

def test_with_app(application_fixture):
    app = application_fixture()
    # app is pre-configured for testing
```

### Database fixture

```python
from tests.fixtures.databases import database_fixture

def test_with_db(database_fixture):
    db = database_fixture()  # In-memory SQLite database
    # Use the database for testing
```

### Security fixture

```python
from tests.fixtures.security import security_fixture

def test_with_auth(security_fixture):
    auth = security_fixture()  # Pre-configured auth with test credentials
```

### Studio fixture

```python
from tests.fixtures.studio import studio_fixture

def test_studio(studio_fixture):
    studio = studio_fixture()  # Studio app with test configuration
```

## Mocking

### Mocking dependencies

```python
from unittest.mock import Mock

def test_with_mock():
    mock_service = Mock()
    mock_service.get_data.return_value = {"result": "mocked"}

    app.dependency_overrides[get_service] = lambda: mock_service

    client = TestClient(app)
    response = client.get("/data")
    assert response.json()["result"] == "mocked"
```

### Mocking external calls

```python
from unittest.mock import patch

@patch("myapp.services.email.send")
def test_send_email(mock_send, app):
    mock_send.return_value = True

    client = TestClient(app)
    response = client.post("/register", json={"email": "test@example.com"})
    assert response.status_code == 201
    mock_send.assert_called_once_with("test@example.com", "Welcome")
```

## WebSocket Testing

Test WebSocket endpoints with the WebSocket test client:

```python
from ultraf.testing.websocket import WebSocketTestClient

def test_websocket(app):
    client = WebSocketTestClient(app)
    socket = client.connect("/ws")

    # Send and receive messages
    socket.send_text("Hello")
    response = socket.receive_text()
    assert response == "Echo: Hello"

    socket.close()
```

### Testing WebSocket authentication

```python
def test_ws_auth(app):
    client = WebSocketTestClient(app)

    # Without auth — should fail
    socket = client.connect("/ws", query={"token": "invalid"})
    assert socket.closed

    # With valid auth
    socket = client.connect("/ws", query={"token": "valid-token"})
    assert not socket.closed
    socket.close()
```

## Database Testing

### In-memory SQLite

Use an in-memory SQLite database for fast, isolated tests:

```python
@pytest.fixture
def test_db():
    engine = DatabaseEngine("sqlite://:memory:")
    engine.create_tables(users_table)
    yield engine
    engine.close()
```

### Test transactions

Use transactions to roll back after each test:

```python
@pytest.fixture
def test_db():
    engine = DatabaseEngine("sqlite:///:memory:")
    with engine.transaction() as tx:
        tx.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
        tx.execute("INSERT INTO users (name) VALUES ('Test')")
        yield engine
        # Transaction rolls back automatically
```

## Test Configuration

### pytest configuration

UltraF tests use `pytest`. Configure in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
asyncio_mode = "auto"
```

### Running tests

```bash
# Run all tests
pytest tests/

# Run a specific test file
pytest tests/test_hello.py

# Run with verbose output
pytest tests/ -v

# Run a specific test
pytest tests/test_hello.py::test_hello
```

### Test suite organization

| Directory | Purpose |
| --- | --- |
| `tests/unit/` | Unit tests for individual components |
| `tests/integration/` | Integration tests for multiple components |
| `tests/security/` | Security-focused tests |
| `tests/conformance/` | Protocol and semantic conformance tests |
| `tests/studio/` | Studio-specific tests |
| `tests/deployment/` | Deployment and production tests |
| `tests/compatibility/` | Cross-version and integration compatibility |

## Summary

- Use `TestClient` to make in-process requests against your application
- Use `AsyncClient` for async endpoints
- Override dependencies with `app.dependency_overrides` to test with fakes
- Use fixtures for pre-configured databases, clients, and applications
- Mock external calls with `unittest.mock`
- Test WebSockets with `WebSocketTestClient`
- Use in-memory SQLite for fast, isolated database tests
- Organize tests into unit, integration, security, and conformance suites

See [Dependency Injection](dependency-injection.md) for the dependency override pattern, and [Configuration](configuration.md) for test configuration.
