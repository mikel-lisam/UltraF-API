# Response Handling

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

UltraF provides a rich set of response types for every output format you need: JSON, text, HTML,
redirects, files, streaming, and Server-Sent Events. Endpoints can return plain Python objects
(auto-serialized to JSON) or explicit response objects for full control.

## Table of Contents

- [Returning Data](#returning-data)
- [JSON Responses](#json-responses)
- [Text and HTML Responses](#text-and-html-responses)
- [Redirects](#redirects)
- [File Responses](#file-responses)
- [Streaming Responses](#streaming-responses)
- [Server-Sent Events](#server-sent-events)
- [Status Codes](#status-codes)
- [Response Headers and Cookies](#response-headers-and-cookies)
- [Response Configuration](#response-configuration)

## Returning Data

The simplest way to return data is to return a Python object directly. UltraF automatically
serializes it to JSON:

```python
@app.get("/hello")
def hello():
    return {"message": "Hello"}           # → JSON

@app.get("/list")
def list_items():
    return [{"id": 1}, {"id": 2}]        # → JSON array

@app.get("/number")
def number():
    return 42                            # → JSON number
```

You can also return a tuple to set the status code:

```python
@app.post("/create")
def create():
    return {"created": True}, 201       # status code 201
```

## JSON Responses

For explicit control, use `JSONResponse`:

```python
from ultraf.responses import JSONResponse

@app.get("/explicit")
def explicit():
    return JSONResponse(
        content={"name": "UltraF", "version": "0.2.0"},
        status_code=200,
        headers={"x-custom": "value"},
    )
```

`JSONResponse` accepts:

| Parameter | Type | Description |
| --- | --- | --- |
| `content` | `Any` | The data to serialize (dict, list, etc.) |
| `status_code` | `int` | HTTP status code |
| `headers` | `dict` | Additional response headers |
| `media_type` | `str` | Content-Type (defaults to `application/json`) |

## Text and HTML Responses

```python
from ultraf.responses import TextResponse, HTMLResponse

@app.get("/text")
def text():
    return TextResponse("Hello, world!")

@app.get("/page")
def page():
    return HTMLResponse("<h1>Welcome</h1><p>Hello from UltraF</p>")
```

## Redirects

Use `RedirectResponse` to send a 307, 302, or 301 redirect:

```python
from ultraf.responses import RedirectResponse

@app.get("/old-path")
def old():
    return RedirectResponse("/new-path", status_code=301)

@app.get("/login-success")
def success():
    # 307 Temporary Redirect preserves the request method
    return RedirectResponse("/dashboard", status_code=307)
```

| Status code | When to use |
| --- | --- |
| `301` | Permanent redirect — the resource has moved permanently |
| `302` | Found — temporary redirect (common for login flows) |
| `307` | Temporary — the request method must not change |
| `308` | Permanent — the request method must not change |

## File Responses

Serve files with `FileResponse`:

```python
from ultraf.responses import FileResponse

@app.get("/download/report")
def download():
    return FileResponse("reports/2026-report.pdf", filename="annual-report.pdf")
```

`FileResponse` streams the file efficiently and sets the correct `Content-Type` and
`Content-Disposition` headers.

## Streaming Responses

For large or dynamic responses, stream data in chunks using `StreamingResponse`:

```python
from ultraf.responses import StreamingResponse

async def generate_data():
    for i in range(1000):
        yield f"data-{i}\n"

@app.get("/stream")
async def stream():
    return StreamingResponse(generate_data(), media_type="text/plain")
```

The generator can be async or sync. Streaming is ideal for large datasets, file downloads,
and real-time data feeds. See [Streaming](streaming.md) for advanced patterns.

## Server-Sent Events

For one-way real-time updates from server to client, use `SSEResponse`:

```python
from ultraf.responses import SSEResponse

async def events():
    yield SSEResponse.event("started", data="begin")
    yield SSEResponse.event("progress", data="50%")
    yield SSEResponse.event("done", data="complete")

@app.get("/events")
async def sse():
    return SSEResponse(events())
```

See [Server-Sent Events](server-sent-events.md) for the complete guide.

## Status Codes

Set the HTTP status code explicitly when needed:

```python
from ultraf.responses import JSONResponse

@app.get("/not-found")
def not_found():
    return JSONResponse({"error": "Not found"}, status_code=404)

@app.post("/conflict")
def conflict():
    return JSONResponse({"error": "Conflict"}, status_code=409)
```

You can also set a default status code on a route:

```python
@app.post("/created", status_code=201)
def created():
    return {"created": True}  # automatically returns 201
```

See [Status Codes](status-codes.md) for the full reference.

## Response Headers and Cookies

Add custom headers and cookies to any response:

```python
from ultraf.responses import JSONResponse

@app.get("/secure")
def secure():
    response = JSONResponse({"ok": True})
    response.headers["x-content-type-options"] = "nosniff"
    response.cookies["session"] = "abc123"
    response.cookies["session"].httponly = True
    response.cookies["session"].max_age = 3600
    return response
```

### Setting cookies

```python
response.cookies["name"] = "value"
response.cookies["name"].path = "/"
response.cookies["name"].httponly = True   # not accessible via JavaScript
response.cookies["name"].secure = True     # only over HTTPS
response.cookies["name"].samesite = "Lax"
response.cookies["name"].max_age = 86400   # 1 day in seconds
```

## Response Configuration

| Configuration | How | Description |
| --- | --- | --- |
| Status code | Tuple `(data, status)` or `JSONResponse(status_code=)` | HTTP response code |
| Headers | `response.headers[...]` or `JSONResponse(headers=)` | Custom response headers |
| Cookies | `response.cookies[...]` | Set cookies with attributes |
| Media type | `media_type` parameter | Content-Type header |
| Default status | `@app.get(path, status_code=201)` | Route-level default status |

## Summary

- Return Python objects directly for automatic JSON serialization
- Use explicit response types (`JSONResponse`, `TextResponse`, `HTMLResponse`, `RedirectResponse`, `FileResponse`, `StreamingResponse`, `SSEResponse`) for full control
- Set status codes via tuples, route config, or response objects
- Add headers and cookies to any response object

See [Request Handling](request-handling.md) for how to read request data, and [Validation](validation.md) for validating and serializing data with models.
