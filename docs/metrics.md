# Metrics

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

UltraF provides application metrics collection for monitoring performance, throughput, and
system health. Metrics are exposed via the health system and can be integrated with external
monitoring systems.

## Table of Contents

- [Metrics Overview](#metrics-overview)
- [Metric Types](#metric-types)
- [Counting Metrics](#counting-metrics)
- [Timing Metrics](#timing-metrics)
- [Gauge Metrics](#gauge-metrics)
- [Exposing Metrics](#exposing-metrics)
- [Metrics Integration](#metrics-integration)

## Metrics Overview

Metrics are quantitative measurements collected during application operation:

| Metric type | Description | Example |
| --- | --- | --- |
| **Counter** | Monotonically increasing value | Total requests processed |
| **Timer** | Duration distribution (p50, p95, p99) | Request latency |
| **Gauge** | Current value | Active connections |

UltraF's metrics system is designed to be lightweight and extensible, with a clean API for
collecting and exposing metrics.

## Metric Types

### Counter

A counter tracks how many times something happened. It only increases:

```python
from ultraf.observability.metrics import Counter

requests_total = Counter("http_requests_total", description="Total HTTP requests processed")

@app.get("/hello")
async def hello():
    requests_total.inc()  # Increment the counter
    return {"message": "Hello"}
```

### Timer

A timer measures the duration of operations and computes percentiles:

```python
from ultraf.observability.metrics import Timer

request_timer = Timer("http_request_duration_ms", description="HTTP request duration")

@app.get("/hello")
async def hello():
    with request_timer.time():
        return {"message": "Hello"}
```

The timer records the duration and updates latency distributions (p50, p95, p99, mean, count).

### Gauge

A gauge tracks a value that can go up or down:

```python
from ultraf.observability.metrics import Gauge

active_connections = Gauge("active_connections", description="Current active connections")

@app.websocket("/ws")
async def ws_handler(socket):
    await socket.accept()
    active_connections.inc()
    try:
        # ... handle messages ...
    finally:
        active_connections.dec()
```

## Counting Metrics

Counters track cumulative counts with optional labels:

```python
# Simple counter
requests_total = Counter("http_requests_total")

# Counter with labels (dimensions)
requests_total = Counter(
    "http_requests_total",
    labels=["method", "status"],
)

@app.get("/hello")
async def hello():
    requests_total.inc(labels={"method": "GET", "status": "200"})
    return {"message": "Hello"}
```

### Label dimensions

Labels let you break down metrics by dimension:

| Label | Values |
| --- | --- |
| `method` | GET, POST, PUT, DELETE |
| `status` | 200, 404, 500, etc. |
| `endpoint` | Route path |
| `client` | Client IP or region |

## Timing Metrics

Timers measure operation duration and provide percentile statistics:

```python
from ultraf.observability.metrics import Timer

db_query_timer = Timer("database_query_duration_ms", labels=["table"])

@app.get("/users")
async def list_users(db=inject(get_db)):
    with db_query_timer.time(labels={"table": "users"}):
        users = db.query("SELECT * FROM users")
    return {"users": users}
```

### Timer statistics

After recording measurements, a timer provides:

| Stat | Description |
| --- | --- |
| `count` | Number of measurements |
| `mean` | Average duration |
| `min` | Minimum duration |
| `max` | Maximum duration |
| `p50` | 50th percentile (median) |
| `p95` | 95th percentile |
| `p99` | 99th percentile |

```python
stats = db_query_timer.stats(labels={"table": "users"})
# → {"count": 150, "mean": 23.4, "min": 1.2, "max": 145.3, "p50": 18.0, "p95": 45.2, "p99": 89.1}
```

## Gauge Metrics

Gauges track current values that fluctuate:

```python
from ultraf.observability.metrics import Gauge

queue_size = Gauge("background_queue_size")

def add_task(task):
    queue.add(task)
    queue_size.set(len(queue))

def process_task():
    task = queue.pop()
    queue_size.set(len(queue))
```

### Gauge operations

```python
queue_size.set(42)     # Set to an absolute value
queue_size.inc()       # Increment by 1
queue_size.dec()       # Decrement by 1
queue_size.inc(5)      # Increment by 5
```

## Exposing Metrics

Expose metrics via a dedicated endpoint:

```python
from ultraf.observability.metrics import MetricsRegistry

registry = MetricsRegistry()
registry.register(requests_total)
registry.register(request_timer)
registry.register(active_connections)

@app.get("/metrics")
async def metrics():
    return JSONResponse(registry.collect())
```

### Metrics output

The `/metrics` endpoint returns a structured JSON snapshot:

```json
{
  "http_requests_total": {
    "count": 1523,
    "by_label": {
      "method=GET,status=200": 1200,
      "method=POST,status=201": 323
    }
  },
  "http_request_duration_ms": {
    "count": 1523,
    "mean": 23.4,
    "min": 1.2,
    "max": 145.3,
    "p50": 18.0,
    "p95": 45.2,
    "p99": 89.1
  },
  "active_connections": {
    "value": 12
  }
}
```

## Metrics Integration

### Integration with monitoring systems

Export metrics to external monitoring systems (Prometheus, Datadog, etc.):

```python
from ultraf.observability.metrics import MetricsRegistry

registry = MetricsRegistry()

# Register all metrics
registry.register(requests_total)
registry.register(request_timer)

# Expose in Prometheus format
@app.get("/metrics")
async def prometheus_metrics():
    return PlainTextResponse(registry.prometheus_format())
```

### Periodic metric snapshots

```python
import asyncio

async def export_metrics_periodically():
    while True:
        snapshot = registry.collect()
        # Send to monitoring system
        await monitoring.send(snapshot)
        await asyncio.sleep(60)  # Every minute

# Start the exporter
asyncio.create_task(export_metrics_periodically())
```

## Summary

- **Counters** track cumulative counts — use for total requests, errors, etc.
- **Timers** measure duration and provide percentile statistics — use for latency
- **Gauges** track current values — use for active connections, queue size
- Use **labels** to break down metrics by dimension
- Expose metrics via a `/metrics` endpoint
- Integrate with external monitoring systems (Prometheus, Datadog)
- Timer statistics include p50, p95, p99 latency percentiles

See [Tracing](tracing.md) for distributed tracing, [Health Checks](health-checks.md) for health monitoring, and [Observability](architecture/overview.md) for the full observability model.
