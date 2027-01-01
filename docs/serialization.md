# Serialization

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Serialization converts Python objects into JSON-compatible data structures for API responses, and
deserializes JSON request bodies back into Python objects. UltraF handles serialization
automatically for most cases, with explicit control available through response models and
custom serializers.

## Table of Contents

- [Serialization Overview](#serialization-overview)
- [Automatic Serialization](#automatic-serialization)
- [Response Models](#response-models)
- [Serializing Dataclasses](#serializing-dataclasses)
- [Serializing Nested Objects](#serializing-nested-objects)
- [Custom Serialization](#custom-serialization)
- [Deserialization](#deserialization)
- [Date and Time Handling](#date-and-time-handling)
- [Decimal and Numeric Handling](#decimal-and-numeric-handling)
- [Content Negotiation](#content-negotiation)

## Serialization Overview

When an endpoint returns a Python object, UltraF serializes it to JSON automatically:

```python
# Python dict → JSON
@app.get("/users")
async def list_users():
    return {"users": [{"id": 1, "name": "Alice"}]}

# Python dataclass → JSON (if configured)
@app.get("/user")
async def get_user():
    return User(id=1, name="Alice")  # Serialized automatically
```

The serialization pipeline:

```
Python object → Serializer → JSON → HTTP response body
```

## Automatic Serialization

UltraF automatically serializes common Python types to JSON:

| Python type | JSON output |
| --- | --- |
| `dict` | JSON object |
| `list` | JSON array |
| `str` | JSON string |
| `int` | JSON number |
| `float` | JSON number |
| `bool` | `true` / `false` |
| `None` | `null` |

### Returning dicts

```python
@app.get("/users")
async def list_users():
    return {
        "users": [
            {"id": 1, "name": "Alice", "active": True},
            {"id": 2, "name": "Bob", "active": False},
        ]
    }
```

### Returning lists

```python
@app.get("/users")
async def list_users():
    return [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"},
    ]
```

## Response Models

Response models define the exact shape of the response. They control serialization, provide
documentation, and ensure consistency:

```python
from ultraf.validation.models import Model, Field

class UserResponse(Model):
    id: int
    name: str
    email: str

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    user = get_user_by_id(user_id)
    return user
```

### What response models do

1. **Serialize**: Convert the returned object to the model's shape
2. **Validate**: Ensure the response matches the model (optional)
3. **Document**: Generate schema documentation for the API
4. **Filter**: Only include fields defined in the model

### Response model with multiple fields

```python
class OrderResponse(Model):
    order_id: int
    status: str
    total: float
    items: list[str]
    created_at: str

@app.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int):
    return get_order(order_id)
```

## Serializing Dataclasses

Dataclasses are serialized automatically:

```python
from dataclasses import dataclass

@dataclass
class User:
    id: int
    name: str
    email: str
    is_active: bool = True

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return User(id=user_id, name="Alice", email="alice@example.com")
```

### Dataclass with nested dataclass

```python
@dataclass
class Address:
    street: str
    city: str
    country: str

@dataclass
class User:
    id: int
    name: str
    address: Address

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return User(
        id=user_id,
        name="Alice",
        address=Address(street="1 Main St", city="Nairobi", country="KE"),
    )
```

## Serializing Nested Objects

Nested objects, lists, and dicts are serialized recursively:

```python
@app.get("/organizations")
async def list_organizations():
    return {
        "organizations": [
            {
                "id": 1,
                "name": "Acme Corp",
                "members": [
                    {"id": 1, "name": "Alice", "role": "admin"},
                    {"id": 2, "name": "Bob", "role": "member"},
                ],
                "tags": ["tech", "finance"],
            }
        ]
    }
```

### Nested response model

```python
class MemberResponse(Model):
    id: int
    name: str
    role: str

class OrganizationResponse(Model):
    id: int
    name: str
    members: list[MemberResponse]

@app.get("/organizations/{org_id}", response_model=OrganizationResponse)
async def get_organization(org_id: int):
    return get_organization(org_id)
```

## Custom Serialization

For types that don't serialize automatically, use a custom serializer or convert manually:

### Manual conversion

```python
from datetime import datetime

@app.get("/events")
async def list_events():
    events = get_events()
    return {
        "events": [
            {
                "id": e.id,
                "name": e.name,
                "start": e.start_time.isoformat(),  # Convert datetime to string
            }
            for e in events
        ]
    }
```

### Custom serializer

```python
def serialize_datetime(dt: datetime) -> str:
    return dt.isoformat()

def serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "created_at": serialize_datetime(user.created_at),
    }

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return serialize_user(get_user_by_id(user_id))
```

### Serializer with a field annotation

```python
from ultraf.validation.models import Model, Field, field_serializer

class UserResponse(Model):
    id: int
    name: str
    created_at: datetime

    @field_serializer("created_at")
    def serialize_created_at(self, dt: datetime) -> str:
        return dt.isoformat()

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    return get_user_by_id(user_id)
```

## Deserialization

Deserialization converts JSON request bodies into Python objects via validation models:

```python
from ultraf.validation.models import Model, Field

class CreateUser(Model):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(pattern=r"^[\w\.]+@[\w\.]+\.\w+$")

@app.post("/users")
async def create_user(data: CreateUser):
    # `data` is a validated CreateUser instance
    return {"id": create_user(data.name, data.email)}, 201
```

### Deserialization with nested models

```python
class AddressInput(Model):
    street: str
    city: str
    country: str

class CreateUser(Model):
    name: str
    email: str
    address: AddressInput

@app.post("/users")
async def create_user(data: CreateUser):
    return {
        "name": data.name,
        "email": data.email,
        "address": {
            "street": data.address.street,
            "city": data.address.city,
            "country": data.address.country,
        },
    }, 201
```

### Reading raw JSON and deserializing manually

```python
import json
from ultraf.validation.models import Model, Field

class CreateUser(Model):
    name: str = Field(min_length=1)
    email: str

@app.post("/users")
async def create_user(request: Request = inject()):
    raw = await request.json()
    data = CreateUser.model_validate(raw)
    return {"user": data.model_dump()}, 201
```

## Date and Time Handling

Dates and datetimes need explicit serialization to JSON-compatible strings:

### ISO format

```python
from datetime import datetime

@app.get("/events/{event_id}")
async def get_event(event_id: int):
    event = get_event(event_id)
    return {
        "id": event.id,
        "name": event.name,
        "start_time": event.start_time.isoformat(),
        "end_time": event.end_time.isoformat(),
    }
```

### Timestamp (Unix epoch)

```python
import time

@app.get("/events/{event_id}")
async def get_event(event_id: int):
    event = get_event(event_id)
    return {
        "id": event.id,
        "start_ts": int(event.start_time.timestamp()),
    }
```

## Decimal and Numeric Handling

`Decimal` values should be converted to strings to preserve precision:

```python
from decimal import Decimal

@app.get("/products/{product_id}")
async def get_product(product_id: int):
    product = get_product(product_id)
    return {
        "id": product.id,
        "name": product.name,
        "price": str(product.price),  # "99.99" — preserve precision
    }
```

## Summary

- UltraF **automatically serializes** dicts, lists, and common Python types to JSON
- Use **response models** to control the exact response shape and document the API
- **Dataclasses** are serialized automatically, including nested ones
- For types that don't serialize automatically (datetime, Decimal), use **manual conversion**
 or a **custom serializer**
- **Deserialization** via validation models converts JSON request bodies into typed objects
- Convert `datetime` to ISO format or timestamps
- Convert `Decimal` to strings to preserve precision

See [Validation](validation.md) for the full model and field system, [Response Handling](response-handling.md) for response classes, and [Request Handling](request-handling.md) for reading JSON request bodies.


## Content Negotiation

The `negotiate()` helper picks the best response format based on the client's
`Accept` header. It supports `text/html`, `text/plain`, and `application/json`,
ordered by the client's quality values:

```python
from ultraf.responses import negotiate

@app.get("/content")
async def content(request):
    data = {"message": "Hello", "count": 1}
    # Returns HTML for browsers, JSON for API clients
    return negotiate(request.headers.get("accept"), data)
```

- `text/html` output is HTML-escaped so nested content cannot inject markup.
- `text/plain` returns the raw string representation.
- `application/json` (and the `*/*` wildcard) returns a JSON response.
- If no `Accept` header is present, JSON is the default.

For more control over response formats, combine `negotiate()` with
[Response Handling](response-handling.md).
