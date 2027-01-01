# Request Handling

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Every route endpoint receives an `Request` object (or individual parameters via dependency
injection). The `Request` object gives you access to the method, URL, headers, query parameters,
path parameters, cookies, and asynchronous body readers.

## Table of Contents

- [The Request Object](#the-request-object)
- [Query Parameters](#query-parameters)
- [Path Parameters](#path-parameters)
- [Headers](#headers)
- [Cookies](#cookies)
- [Body: JSON, Text, and Forms](#body-json-text-and-forms)
- [Raw Body Access](#raw-body-access)
- [Accessing the Request in Endpoints](#accessing-the-request-in-endpoints)
- [Typed Parameters via Dependency Injection](#typed-parameters-via-dependency-injection)

## The Request Object

The `Request` object is the core interface for accessing incoming request data. It's available
as the first parameter of any endpoint function:

```python
from ultraf import Application, get

app = Application()

@app.get("/info")
async def info(request):
    method = request.method        # "GET"
    url = request.url              # full URL
    path = request.path            # "/info"
    return {"method": method, "path": path}
```

### Request properties

| Property / Method | Returns | Description |
| --- | --- | --- |
| `request.method` | `str` | HTTP method (GET, POST, etc.) |
| `request.url` | `str` | Full URL string |
| `request.path` | `str` | URL path without query string |
| `request.scheme` | `str` | `"http"` or `"https"` |
| `request.host` | `str` | Host header value |
| `request.query` | `QueryParams` | Query parameter mapping |
| `request.headers` | Mapping | All request headers |
| `request.state` | object | Request-scoped state storage |

## Query Parameters

Query parameters are accessed via the `query` property, which returns a `QueryParams` mapping:

```python
@app.get("/search")
async def search(request):
    term = request.query.get("q", "")
    page = int(request.query.get("page", "1"))
    return {"term": term, "page": page}
```

Query parameters are strings — convert them to the types you need. For typed parameter
validation, use [dependency injection](#typed-parameters-via-dependency-injection) or
[models](validation.md).

## Path Parameters

Path parameters declared in the route are passed as function arguments:

```python
@app.get("/users/{user_id:int}/posts/{post_id:int}")
async def get_post(user_id: int, post_id: int):
    return {"user_id": user_id, "post_id": post_id}
```

With type converters, `user_id` and `post_id` are already coerced to `int` — invalid values
return a 400 automatically. See [Routing](routing.md#type-converters) for the full converter list.

## Headers

Access individual headers with `request.header(name)` or the full headers mapping:

```python
@app.get("/check")
async def check(request):
    auth = request.header("authorization")
    content_type = request.headers.get("content-type", "")
    return {"auth": auth is not None, "content_type": content_type}
```

### Common headers

```python
accept = request.header("accept")
user_agent = request.header("user-agent")
ip = request.header("x-forwarded-for")
```

## Cookies

Cookies are parsed and available via `request.cookies`:

```python
@app.get("/profile")
async def profile(request):
    session_id = request.cookies.get("session_id")
    theme = request.cookies.get("theme", "light")
    return {"session": session_id, "theme": theme}
```

## Body: JSON, Text, and Forms

The body is read asynchronously. UltraF provides typed readers for common formats:

```python
@app.post("/users")
async def create_user(request):
    # JSON body — returns a parsed dict or list
    data = await request.json()
    return {"created": data}, 201

@app.post("/notes")
async def create_note(request):
    # Text body
    text = await request.text()
    return {"note": text}, 201

@app.post("/login")
async def login(request):
    # URL-encoded form data
    form = await request.form()
    return {"username": form.get("username")}
```

### JSON reading

`await request.json()` parses the body as JSON. If the body is not valid JSON, it raises an error.

```python
@app.post("/items")
async def create_item(request):
    data = await request.json()
    # data is a dict or list — validate with a model
    item = ItemModel(**data)
    return item.model_dump()
```

### Form data

`await request.form()` parses `application/x-www-form-urlencoded` or `multipart/form-data`:

```python
@app.post("/upload")
async def upload(request):
    form = await request.form()
    name = form.get("name")
    file = form.get("file")  # for multipart file uploads
    return {"name": name, "filename": file.filename if file else None}
```

### File uploads (multipart)

For file uploads, annotate a parameter as `UploadFile` and UltraF injects the
parsed file from the multipart body. Use `await request.files()` to access all
uploaded files:

```python
from ultraf import UploadFile

@app.post("/avatar")
async def set_avatar(avatar: UploadFile):
    data = await avatar.read()
    return {"filename": avatar.filename, "size": avatar.size,
            "content_type": avatar.content_type}
```

`UploadFile` exposes:

| Attribute / Method | Description |
| --- | --- |
| `filename` | The client-supplied filename |
| `file` | A binary file object backing the upload |
| `content_type` | The part's Content-Type, if provided |
| `size` | Byte length of the uploaded payload |
| `await read()` | Read and return the full file bytes |
| `await close()` | Close the underlying file object |

You can also access files directly from the request:

```python
@app.post("/documents")
async def upload_documents(request):
    files = await request.files()  # dict[str, UploadFile]
    for name, upload in files.items():
        data = await upload.read()
        # process each file...
    return {"count": len(files)}
```

To accept multiple files for one field, annotate with `list[UploadFile]`.

## Raw Body Access

For complete control, read the raw bytes:

```python
@app.post("/raw")
async def raw(request):
    raw_bytes = await request.body()
    return {"size": len(raw_bytes), "first_byte": raw_bytes[0] if raw_bytes else 0}
```

## Accessing the Request in Endpoints

There are two patterns for receiving the request:

### Pattern 1: Request as the first argument

```python
@app.get("/path")
async def handler(request):
    return {"path": request.path}
```

### Pattern 2: Request injected via dependency

```python
from ultraf.dependencies import inject
from ultraf.requests import Request

@app.get("/injected")
async def handler(request: Request = inject()):
    return {"path": request.path}
```

The dependency injection pattern is preferred when you also need other dependencies alongside
the request, because it keeps the function signature clean and testable.

## Typed Parameters via Dependency Injection

For typed query parameters, use a dependency that reads from the request:

```python
from dataclasses import dataclass
from ultraf.dependencies import inject

@dataclass
class Pagination:
    page: int = 1
    per_page: int = 20

def get_pagination(request: Request = inject()) -> Pagination:
    return Pagination(
        page=int(request.query.get("page", 1)),
        per_page=int(request.query.get("per_page", 20)),
    )

@app.get("/items")
async def list_items(pagination: Pagination = inject(get_pagination)):
    # pagination is a typed Pagination object
    return {"page": pagination.page, "per_page": pagination.per_page}
```

This pattern gives you type-safe, validated, and testable parameter access. See
[Dependency Injection](dependency-injection.md) for the full guide.

## Summary

- The `Request` object exposes method, URL, path, headers, query, cookies, and body
- Body readers are async: `await request.json()`, `await request.text()`, `await request.form()`, `await request.body()`
- Path parameters are passed as function arguments with type conversion
- Use dependency injection for typed, validated parameter access

See [Response Handling](response-handling.md) for how to return data from your endpoints.
