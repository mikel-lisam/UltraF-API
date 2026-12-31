# Tracing

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

UltraF provides distributed tracing support for tracking requests across services and operations.
Tracing helps you understand the flow of a request, identify bottlenecks, and diagnose performance
issues across your entire system.

## Table of Contents

- [Tracing Overview](#tracing-overview)
- [Spans](#spans)
- [Trace Context](#trace-context)
- [Instrumenting Endpoints](#instrumenting-endpoints)
- [Distributed Tracing](#distributed-tracing)
- [Span Annotations](#span-annotations)
- [Tracing Integration](#tracing-integration)

## Tracing Overview

Tracing records the path of a request through your system as a series of **spans**:

```
Request → [Span: GET /users] → [Span: DB query] → [Span: cache lookup] → Response
```

Each span represents a unit of work with a start time, end time, and metadata. A group of related
spans forms a **trace**.

### Key concepts

| Concept | Description |
| --- | --- |
| **Trace** | The full journey of a request through the system |
| **Span** | A single unit of work within a trace |
| **Span context** | Information identifying which trace and span a span belongs to |
| **Parent span** | The span that initiated a child span |

## Spans

A span represents a single unit of work:

```python
from ultraf.observability.tracing import tracer

@app.get("/users")
async def list_users():
    # Create a span for this operation
    with tracer.span("list_users") as span:
        span.set_tag("endpoint", "/users")

        # Nested spans for sub-operations
        with tracer.span("db_query") as db_span:
            db_span.set_tag("query", "SELECT * FROM users")
            users = db.query("SELECT * FROM users")

        with tracer.span("serialize") as serialize_span:
            data = serialize(users)

        return {"users": data}
```

### Span types

| Type | Use |
| --- | --- |
| **Internal span** | A unit of work inside your service |
| **Client span** | A call from your service to another service |
| **Server span** | Receiving a request from another service |

## Trace Context

Trace context is propagated between services so spans can be linked across a distributed system:

```python
from ultraf.observability.tracing import tracer, get_trace_context

@app.get("/users")
async def list_users(request: Request = inject()):
    # Get the incoming trace context
    context = get_trace_context(request)

    with tracer.span("list_users", context=context) as span:
        span.set_tag("endpoint", "/users")
        return {"users": get_users()}
```

### Context propagation

When making outbound HTTP calls, propagate the trace context:

```python
from ultraf.observability.tracing import get_current_context

@app.get("/orders")
async def get_orders():
    context = get_current_context()

    with tracer.span("fetch_user_orders", context=context) as span:
        # Propagate context to downstream service
        response = await httpx.get(
            "https://user-service/orders",
            headers={**context.to_headers()},
        )
        return {"orders": response.json()}
```

## Instrumenting Endpoints

### Automatic endpoint tracing

UltraF can automatically create a span for every endpoint:

```python
from ultraf.observability.tracing import trace_endpoint

# Wrap an endpoint to add tracing
@trace_endpoint(name="get_user")
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return {"user": get_user_by_id(user_id)}
```

### Manual endpoint tracing

For more control, create spans manually inside the endpoint:

```python
@app.get("/users/{user_id}")
async def get_user(user_id: int, request: Request = inject()):
    context = get_trace_context(request)
    with tracer.span("get_user", context=context) as span:
        span.set_tag("user_id", user_id)
        user = get_user_by_id(user_id)
        return {"user": user}
```

## Distributed Tracing

In a microservices architecture, trace context propagates across services:

```
Client → [Service A: server span] → [Service A: client span] → [Service B: server span] → ...
```

### Making traced HTTP calls

```python
from ultraf.observability.tracing import tracer, get_current_context
import httpx

@app.get("/orders")
async def get_orders():
    context = get_current_context()

    with tracer.span("call_user_service", context=context, span_type="client") as span:
        span.set_tag("service", "user-service")
        span.set_tag("endpoint", "/users")

        response = await httpx.get(
            "https://user-service/users",
            headers={**context.to_headers()},  # Propagate trace context
        )
        return {"users": response.json()}
```

### Receiving traced requests

When a downstream service receives a request with trace headers, it extracts the context and
creates a child span:

```python
@app.get("/users")
async def list_users(request: Request = inject()):
    # Extract incoming trace context from headers
    context = get_trace_context(request)

    with tracer.span("list_users", context=context) as span:
        span.set_tag("endpoint", "/users")
        return {"users": get_users()}
```

## Span Annotations

Spans support annotations and tags for rich metadata:

### Tags

```python
with tracer.span("process_payment") as span:
    span.set_tag("payment_id", payment_id)
    span.set_tag("amount", amount)
    span.set_tag("currency", "USD")
    span.set_tag("status", "success")
```

### Events

Record discrete events within a span:

```python
with tracer.span("process_payment") as span:
    span.set_tag("payment_id", payment_id)
    span.add_event("validation_started")
    span.add_event("validation_passed")
    span.add_event("db_write_completed")
```

### Span errors

Record errors on a span:

```python
with tracer.span("process_payment") as span:
    try:
        process(payment)
        span.set_tag("status", "success")
    except PaymentError as e:
        span.set_tag("status", "error")
        span.set_tag("error.message", str(e))
        span.record_error(e)
        raise
```

## Tracing Integration

### Integration with tracing backends

UltraF's tracing is designed to be backend-agnostic. You can integrate with systems like
Jaeger, Zipkin, OTel, or Datadog:

```python
from ultraf.observability.tracing import Tracer, SpanExporter

# Create a tracer with an exporter
tracer = Tracer(
    service_name="ultraf-api",
    exporter=JaegerExporter(agent_host="localhost", agent_port=6831),
)
```

### Sampling

Control which traces are recorded to reduce overhead:

```python
tracer = Tracer(
    service_name="ultraf-api",
    sampler=TraceIdSampler(rate=0.1),  # Sample 10% of traces
)
```

## Summary

- **Spans** represent single units of work; **traces** are collections of related spans
- Create spans with `tracer.span(name, context=...)` for nested operations
- **Trace context** propagates across services via HTTP headers
- Automatic endpoint tracing with `@trace_endpoint` or manual span creation
- Use **tags** and **events** for rich span metadata
- Record errors on spans for debugging
- Integrate with backends (Jaeger, Zipkin, OTel) via exporters
- Use **sampling** to control tracing overhead in production

See [Metrics](metrics.md) for quantitative measurements, [Logging](logging.md) for structured logging, and [Health Checks](health-checks.md) for health monitoring.
