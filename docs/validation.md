# Validation

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Validation is how UltraF ensures the data entering your application is correct and safe. UltraF
uses a **Pydantic-compatible model system** with typed fields, validators, and serialization. Models
validate input on the way in and serialize output on the way out.

## Table of Contents

- [The Model System](#the-model-system)
- [Defining Models](#defining-models)
- [Field Types](#field-types)
- [Field Constraints](#field-constraints)
- [Custom Validators](#custom-validators)
- [Validation in Endpoints](#validation-in-endpoints)
- [Response Serialization](#response-serialization)
- [Validation Errors](#validation-errors)

## The Model System

UltraF models are typed data classes that:

1. **Validate** input data — checking types, constraints, and custom rules
2. **Serialize** output data — converting models back to dicts/JSON
3. **Integrate with OpenAPI** — automatically generating schemas for the API documentation

Models are Pydantic-compatible, so if you've used Pydantic before, the patterns are familiar.

## Defining Models

Define models using dataclasses or Pydantic-style classes:

```python
from ultraf.models import Field
from dataclasses import dataclass

@dataclass
class User:
    id: int
    name: str
    email: str
    active: bool = True
```

Using `Field` for constraints:

```python
from dataclasses import dataclass, field
from ultraf.models import Field

@dataclass
class User:
    id: int
    name: Field[str, min_length=1, max_length=100]
    email: Field[str]
    age: Field[int, ge=0, le=150] = 0
    tags: list[str] = field(default_factory=list)
```

## Field Types

UltraF supports all standard Python types:

```python
@dataclass
class Product:
    name: str
    price: float
    quantity: int
    active: bool
    tags: list[str]
    properties: dict[str, str]
    metadata: dict | None
```

### Nested models

Models can reference other models:

```python
@dataclass
class Address:
    street: str
    city: str
    country: str

@dataclass
class User:
    name: str
    address: Address
```

## Field Constraints

Constraints validate and restrict field values:

| Constraint | Meaning | Example |
| --- | --- | --- |
| `min_length` | Minimum string length | `Field[str, min_length=1]` |
| `max_length` | Maximum string length | `Field[str, max_length=255]` |
| `ge` | Greater than or equal | `Field[int, ge=0]` |
| `le` | Less than or equal | `Field[int, le=100]` |
| `gt` | Greater than | `Field[float, gt=0]` |
| `lt` | Less than | `Field[float, lt=1000]` |
| `min_items` | Minimum list length | `Field[list, min_items=1]` |
| `max_items` | Maximum list length | `Field[list, max_items=50]` |
| `pattern` | Regex pattern (strings) | `Field[str, pattern=r"^[a-z]+$"]` |

### Example with constraints

```python
from dataclasses import dataclass
from ultraf.models import Field

@dataclass
class SignupForm:
    username: Field[str, min_length=3, max_length=30, pattern=r"^[a-zA-Z0-9_]+$"]
    email: Field[str, pattern=r"^[^@]+@[^@]+\\.[^@]+$"]
    age: Field[int, ge=13, le=120]
    score: Field[float, ge=0.0, le=10.0]
```

## Custom Validators

For logic beyond constraints, use custom validators:

```python
from dataclasses import dataclass
from ultraf.models import Field, validate

@dataclass
class Password:
    value: str

    @validate
    def check_strength(self):
        if len(self.value) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not any(c.isupper() for c in self.value):
            raise ValueError("Password must include an uppercase letter")
```

Validators run during model creation. If they raise a `ValueError`, validation fails and the
endpoint returns a **400 Bad Request** with the error message.

### Class-level validators

```python
from dataclasses import dataclass
from ultraf.models import validate

@dataclass
class Transfer:
    from_account: str
    to_account: str
    amount: float

    @validate
    def check_accounts(self):
        if self.from_account == self.to_account:
            raise ValueError("Cannot transfer to the same account")
        if self.amount <= 0:
            raise ValueError("Transfer amount must be positive")
```

## Validation in Endpoints

Validate incoming data by constructing a model from the request body:

```python
from dataclasses import dataclass
from ultraf import Application, post
from ultraf.models import Field

app = Application()

@dataclass
class CreateUser:
    name: Field[str, min_length=1, max_length=100]
    email: Field[str, pattern=r"^[^@]+@[^@]+\\.[^@]+$"]

@app.post("/users")
async def create_user(request):
    data = await request.json()
    user = CreateUser(**data)  # raises ValidationException on invalid data
    # user is now validated and typed
    return {"name": user.name, "email": user.email}, 201
```

If the data is invalid, UltraF returns a **400** response with details about which fields failed.

### Validating query and path parameters

You can validate parameters from the request too:

```python
@app.get("/users/{user_id:int}")
async def get_user(user_id: int):
    if user_id < 1:
        return {"error": "Invalid user ID"}, 400
    return {"id": user_id}
```

For complex query parameter validation, use [dependency injection](dependency-injection.md)
with a typed model.

## Response Serialization

Models serialize back to dicts for JSON output:

```python
@app.get("/users/1")
async def get_user():
    user = User(id=1, name="Alice", email="alice@example.com")
    return user  # automatically serialized to {"id": 1, "name": "Alice", "email": "..."}
```

Use `model_dump()` for explicit serialization:

```python
@app.get("/users/1")
async def get_user():
    user = User(id=1, name="Alice", email="alice@example.com")
    return user.model_dump()
```

## Validation Errors

When validation fails, UltraF returns a structured error response:

```json
{
  "detail": "Validation error",
  "errors": [
    {"field": "email", "message": "value does not match pattern"}
  ]
}
```

With status code **400 Bad Request**. You can customize validation error handling with
[exception handlers](exception-handling.md).

## Summary

- Define models with typed fields and constraints using `Field[...]`
- Use constraints like `min_length`, `max_length`, `ge`, `le`, `pattern`
- Add custom validation logic with `@validate` methods
- Construct models from request data to validate input
- Models auto-serialize to JSON for responses
- Validation failures return 400 with structured error details

See [Request Handling](request-handling.md) for reading input, and [Response Handling](response-handling.md) for controlling output.
