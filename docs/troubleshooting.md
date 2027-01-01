# Troubleshooting

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Solutions to common problems encountered when developing, running, and deploying UltraF
applications. Each section covers the symptom, the cause, and the fix.

## Table of Contents

- [Module Not Found](#module-not-found)
- [Port Already in Use](#port-already-in-use)
- [Studio Cannot Connect](#studio-cannot-connect)
- [Native Build Unavailable](#native-build-unavailable)
- [Database Connection Errors](#database-connection-errors)
- [Validation Errors](#validation-errors)
- [CORS Errors](#cors-errors)
- [Authentication Failures](#authentication-failures)
- [High Memory Usage](#high-memory-usage)
- [Server Not Starting](#server-not-starting)
- [Debugging Checklist](#debugging-checklist)

## Module Not Found

**Symptom:** `ModuleNotFoundError: No module named 'ultraf'`

**Cause:** UltraF is not installed in the active Python environment, or the environment is not
activated.

**Fix:**

```bash
# Activate your virtual environment
source .venv/bin/activate

# Install UltraF
pip install -e .          # From a source checkout
# or
pip install ultraf-api        # From PyPI

# Or set PYTHONPATH when running from source
PYTHONPATH=python python main.py
```

## Port Already in Use

**Symptom:** `Address already in use` when starting the server.

**Cause:** Another process is already listening on the default port (8000).

**Fix:**

```bash
# Use a different port
ultraf dev main:app --port 8001

# Or find and stop the process using port 8000
lsof -i :8000
kill <PID>
```

## Studio Cannot Connect

**Symptom:** The Studio UI shows "Cannot connect to server" or requests fail with connection errors.

**Cause:** The Python application isn't running, or the Vite proxy target doesn't match the server's
host and port.

**Fix:**

1. Ensure the Python application is running: `ultraf dev`
2. Check the Vite proxy configuration in `studio-ui/vite.config.ts` — the proxy target must match
   the server's host and port
3. Verify the server is reachable: `curl http://localhost:8000/health`
4. Check the browser console for specific errors

## Native Build Unavailable

**Symptom:** The native extension fails to build or is unavailable.

**Cause:** The Rust toolchain isn't installed, or the native extension wasn't compiled.

**Fix:**

- The **pure Python runtime** does not require the native extension — UltraF runs without it.
- To build and test the native extension, install Rust and run:

```bash
cargo test --workspace
```

- For the full native build:

```bash
pip install maturin
maturin develop
```

## Database Connection Errors

**Symptom:** `OperationalError: could not connect to server` or `no such table` errors.

**Cause:** Wrong database URL, missing driver, or migrations haven't been run.

**Fix:**

```bash
# Verify the database URL
export ULTRAF_DATABASE_URL="postgresql://user:password@localhost:5432/mydb"

# Install the correct driver
pip install psycopg2-binary   # PostgreSQL
pip install pymysql           # MySQL

# Run migrations
ultraf database migrate main:app --directory migrations

# Check migration status
ultraf database status main:app --directory migrations
```

## Validation Errors

**Symptom:** Requests return **422** with a validation error body.

**Cause:** The request data doesn't match the validation model's constraints.

**Fix:**

Check the error response — it includes the specific field and message:

```json
{
  "error": {
    "message": "Validation failed",
    "code": 422,
    "details": [
      {
        "field": "email",
        "message": "Must be a valid email address"
      }
    ]
  }
}
```

- Verify the request body matches the model's fields
- Check constraints (length, pattern, type)
- Ensure `Content-Type: application/json` is set for JSON requests

## CORS Errors

**Symptom:** Browser blocks requests with CORS errors.

**Cause:** The origin isn't in the CORS allowlist, or CORS middleware isn't configured.

**Fix:**

```python
from ultraf.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://app.example.com"],  # Your frontend origin
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)
```

Or via environment variable:

```bash
export ULTRAF_CORS_ORIGINS="https://app.example.com,https://admin.example.com"
```

## Authentication Failures

**Symptom:** Requests return **401** even with a valid token.

**Cause:** Token expired, wrong signing secret, or missing `Authorization` header.

**Fix:**

- Ensure the `Authorization` header is set: `Authorization: Bearer <token>`
- Check that `ULTRAF_SECRET_KEY` is the same value used to create and verify tokens
- Verify the token hasn't expired
- In development, check the debug logs for the specific JWT error

```python
# Verify token manually
from ultraf.security.jwt import decode_access_token

try:
    data = decode_access_token(token)
    print(data)
except Exception as e:
    print(f"Token invalid: {e}")
```

## High Memory Usage

**Symptom:** The server consumes excessive memory over time.

**Cause:** Large response bodies held in memory, unbounded caching, or background task accumulation.

**Fix:**

- Use **streaming** for large responses: `StreamingResponse` or `FileResponse`
- Limit background task queue size
- Use connection pooling for databases (don't create a new connection per request)
- Set request body limits: `ULTRAF_MAX_REQUEST_BYTES`
- Monitor with the Studio's Observatory or a memory profiler

```python
# Stream large files instead of loading into memory
@app.get("/download/{file_id}")
async def download(file_id: int):
    return FileResponse(f"/data/{file_id}.zip")
```

## Server Not Starting

**Symptom:** The server crashes on startup or exits immediately.

**Cause:** Configuration errors, missing dependencies, or port conflicts.

**Fix:**

1. Run with debug logging to see the full error:

```bash
export ULTRAF_LOG_LEVEL=debug
export ULTRAF_DEBUG=true
ultraf dev
```

2. Check configuration files for syntax errors
3. Run the diagnostics command:

```bash
ultraf doctor
```

4. Verify all dependencies are installed:

```bash
pip install -r requirements.txt
```

5. Check that no other process is using the port (see [Port Already in Use](#port-already-in-use))

## Debugging Checklist

When troubleshooting, work through this checklist:

| Step | Check |
| --- | --- |
| 1 | Is the virtual environment activated and UltraF installed? |
| 2 | Is the server running (`ultraf dev`) and responding to `curl http://localhost:8000/health`? |
| 3 | Are environment variables set correctly (`ULTRAF_*`)? |
| 4 | Are migrations applied (`ultraf database status`)? |
| 5 | Is CORS configured for your frontend origin? |
| 6 | Is authentication configured and the token valid? |
| 7 | Are logs enabled at debug level for more detail? |
| 8 | Does `ultraf doctor` report any issues? |

## Summary

- **Module not found** → activate the environment and install UltraF
- **Port in use** → use a different port with `--port`
- **Studio can't connect** → ensure the server is running and the Vite proxy matches
- **Native build** → the pure Python runtime works without it; install Rust to build natively
- **Database errors** → verify the URL, install the driver, run migrations
- **Validation errors** → check the 422 response details for the specific field issue
- **CORS errors** → configure `CORSMiddleware` with the correct origins
- **Auth failures** → verify the token, header format, and secret key
- **High memory** → stream large responses, limit queues, use connection pooling
- **Server won't start** → check config, run `ultraf doctor`, enable debug logging

See [Configuration](configuration.md) for settings, [Logging](logging.md) for enabling detailed logs, [Deployment](deployment.md) for production issues, and [CLI](cli.md) for diagnostic commands.
