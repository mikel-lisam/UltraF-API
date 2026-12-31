# Performance

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Understanding and optimizing UltraF performance. This guide covers the built-in benchmark suite,
how to measure performance, and practical techniques for building fast APIs.

## Table of Contents

- [Performance Overview](#performance-overview)
- [Running the Benchmarks](#running-the-benchmarks)
- [Benchmark Scenarios](#benchmark-scenarios)
- [Reading the Report](#reading-the-report)
- [Optimization Techniques](#optimization-techniques)
- [Async vs Sync Endpoints](#async-vs-sync-endpoints)
- [Streaming for Large Responses](#streaming-for-large-responses)
- [Connection Pooling](#connection-pooling)
- [Measuring Performance](#measuring-performance)

## Performance Overview

UltraF is designed for high performance with a lightweight core, async request handling, and
efficient serialization. The `benchmarks/` directory contains a comparison suite that measures the
framework across common scenarios so you can understand its characteristics and compare fairly.

## Running the Benchmarks

Run the benchmark comparison suite from the repository root:

```bash
python benchmarks/comparison.py
```

This generates a performance report comparing UltraF across multiple workload scenarios.

### Fair comparison

Keep these constant when comparing results:

- **Hardware** — same machine or identically-sized instances
- **Python version** — same interpreter version
- **Workload** — same request patterns and data sizes
- **Configuration** — same settings (workers, logging, middleware)

Don't compare results across different machines or Python versions — the numbers won't be
meaningful.

## Benchmark Scenarios

The benchmark suite covers these scenarios:

| Scenario | What it measures |
| --- | --- |
| **Plain text** | Minimal endpoint returning a string — baseline overhead |
| **JSON** | Returning a JSON object — serialization overhead |
| **Routing** | Path matching with parameters — routing overhead |
| **Validation** | Validating incoming request models — validation overhead |
| **Serialization** | Converting objects to response models — serialization cost |
| **Middleware** | Request processing through the middleware pipeline |
| **Concurrency** | Handling concurrent requests — throughput |
| **Streaming** | Streaming response performance |
| **Startup** | Application startup time |
| **Memory** | Memory usage characteristics |
| **Database** | Database query performance |

## Reading the Report

The generated report shows metrics for each scenario. Key metrics:

| Metric | Meaning |
| --- | --- |
| **Requests/sec** | Throughput — how many requests per second the server handles |
| **Latency (avg, p50, p95, p99)** | Response time distribution |
| **Memory** | Memory footprint |
| **Startup** | Time to start the application |

### What to look for

- **Baseline overhead** (plain text): the floor for any UltraF endpoint
- **Marginal cost per scenario**: how much each feature (validation, serialization) adds
- **Scaling behavior**: how throughput changes with concurrency
- **Tail latency (p99)**: the worst-case response time — important for user experience

## Optimization Techniques

### 1. Use async endpoints for I/O-bound work

Async endpoints run concurrently and don't block the event loop:

```python
@app.get("/users")
async def list_users(db=inject(get_db)):
    # Async I/O — runs concurrently, high throughput
    users = await db.fetch_all("SELECT * FROM users")
    return {"users": users}
```

### 2. Use sync endpoints for CPU-bound work

Sync endpoints run in a thread pool — use them for CPU-heavy work:

```python
@app.get("/compute")
def compute(data: str):
    # CPU-bound — runs in a thread pool, doesn't block the event loop
    result = heavy_computation(data)
    return {"result": result}
```

### 3. Minimize middleware

Each middleware adds overhead. Only add what's needed:

```python
# Add only required middleware
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
# Avoid unnecessary middleware in performance-critical paths
```

### 4. Stream large responses

Don't load large data into memory — stream it:

```python
@app.get("/export/{data_id}")
async def export(data_id: int):
    # Stream the response instead of building it in memory
    return StreamingResponse(generate_rows(data_id), media_type="text/csv")
```

### 5. Use connection pooling

Reuse database connections via connection pools:

```python
db = Database("postgresql://user:pass@localhost/db", pool_size=10)
```

### 6. Avoid unnecessary validation on read endpoints

Use response models for serialization without re-validating:

```python
@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    return get_user(user_id)  # Serialized, not re-validated
```

## Async vs Sync Endpoints

UltraF handles both async and sync endpoints efficiently:

| Endpoint type | When to use | How it runs |
| --- | --- | --- |
| **Async** (`async def`) | I/O-bound work (database, HTTP, file reads) | Runs on the event loop, concurrent |
| **Sync** (`def`) | CPU-bound work (computation, parsing) | Runs in a thread pool |

### Async endpoints

```python
@app.get("/async")
async def async_endpoint():
    await asyncio.sleep(0)  # Yields to the event loop
    return {"mode": "async"}
```

### Sync endpoints

```python
@app.get("/sync")
def sync_endpoint():
    result = compute()  # Runs in a thread pool
    return {"mode": "sync"}
```

Both run concurrently with other requests — sync endpoints use the thread pool, so they don't block
the event loop.

## Streaming for Large Responses

Stream responses for large data sets to avoid loading everything into memory:

```python
@app.get("/report/{report_id}")
async def generate_report(report_id: int):
    async def stream():
        for chunk in generate_report_chunks(report_id):
            yield chunk

    return StreamingResponse(stream(), media_type="application/octet-stream")
```

Streaming reduces memory usage and provides early response to the client. See
[Streaming](streaming.md) for the full guide.

## Connection Pooling

Database connection pools avoid the overhead of creating a new connection per request:

```python
db = Database(
    "postgresql://user:pass@localhost/db",
    pool_size=10,
    max_overflow=20,
    pool_timeout=30,
)
```

| Parameter | Purpose |
| --- | --- |
| `pool_size` | Number of connections kept in the pool |
| `max_overflow` | Additional connections allowed beyond the pool size |
| `pool_timeout` | Seconds to wait for a connection before failing |

See [Database](database.md#engine-creation) for engine and pool configuration.

## Measuring Performance

### Use the benchmark suite

```bash
python benchmarks/comparison.py
```

### Profile with the Studio

The Studio's **Performance Lab** lets you benchmark endpoints against synthetic workloads and
compare throughput and latency. See [Studio](studio.md#performance-lab).

### Measure latency distributions

Use metrics timers to measure p50, p95, and p99 latency:

```python
from ultraf.observability.metrics import Timer

request_timer = Timer("http_request_duration_ms")

@app.get("/users")
async def list_users():
    with request_timer.time():
        return {"users": get_users()}
```

See [Metrics](metrics.md#timing-metrics) for timer statistics.

### Monitor in production

Use the health and metrics endpoints to monitor production performance:

```bash
curl http://localhost:8000/metrics
curl http://localhost:8000/health/ready
```

## Summary

- Run `python benchmarks/comparison.py` to measure UltraF's performance across scenarios
- Keep **hardware, Python version, and workload constant** for fair comparisons
- The benchmark covers plain text, JSON, routing, validation, serialization, middleware, concurrency,
  streaming, startup, memory, and database scenarios
- Use **async endpoints** for I/O-bound work and **sync endpoints** for CPU-bound work
- **Minimize middleware**, **stream large responses**, and **use connection pooling**
- Measure latency distributions with **metrics timers** (p50, p95, p99)
- Use the **Studio's Performance Lab** to benchmark endpoints

See [Streaming](streaming.md) for streaming details, [Metrics](metrics.md) for latency measurement,
[Database](database.md) for connection pooling, and [Studio](studio.md) for the Performance Lab.
