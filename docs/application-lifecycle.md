# Application Lifecycle

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Understanding the lifecycle of an UltraF application — from creation through startup, request
processing, shutdown, and graceful restart — is essential for managing configuration, resources,
and graceful degradation in production.

## Table of Contents

- [Lifecycle Overview](#lifecycle-overview)
- [Application Creation](#application-creation)
- [Startup Phase](#startup-phase)
- [Running Phase](#running-phase)
- [Shutdown Phase](#shutdown-phase)
- [Lifespan Hooks](#lifespan-hooks)
- [Resource Management](#resource-management)

## Lifecycle Overview

An UltraF application moves through distinct phases:

```
Create → Configure → Startup → Running → Shutdown
```

| Phase | What happens |
| --- | --- |
| **Create** | App object is instantiated, settings loaded, default middleware added |
| **Startup** | Lifespan startup hooks run, database engines connect, schedulers start |
| **Running** | Server accepts requests, routes dispatch, middleware processes each request |
| **Shutdown** | Lifespan shutdown hooks run, connections close, tasks drain gracefully |

## Application Creation

The app is created with `UltraF()`. At this point, the framework:

- Loads configuration (settings, profiles, environment)
- Initializes the route registry
- Prepares default middleware stack
- Creates the dependency injection container

```python
from ultraf.app import UltraF

app = UltraF(
    title="My API",
    version="1.0.0",
    debug=False,
)
```

### Configuration at creation

```python
app = UltraF(
    title="My API",
    version="1.0.0",
    config_file="configs/app.toml",
    profile="production",
)
```

## Startup Phase

When the server starts (via `app.run()`, `ultraf dev`, or `ultraf run`), the startup phase runs:

1. **Lifespan startup hooks** execute (user-defined initialization)
2. **Database engines** connect and run migrations if configured
3. **Background schedulers** and **workers** start
4. **The server** begins listening on the configured host and port

### Startup hooks

Use lifespan hooks to initialize resources before the server accepts traffic:

```python
from ultraf.app import UltraF

app = UltraF()

@app.on_startup
async def startup():
    # Connect to the database
    await db.connect()
    # Start background schedulers
    await scheduler.start()
    print("Application started")

@app.on_shutdown
async def shutdown():
    await scheduler.stop()
    await db.disconnect()
    print("Application shutting down")
```

### Accessing lifespan in the app

```python
app = UltraF()

# Access the lifespan manager for more control
app.lifespan.on_startup(my_startup_func)
app.lifespan.on_shutdown(my_shutdown_func)
```

## Running Phase

During the running phase, each request flows through the pipeline:

```
Request → Middleware → Routing → Endpoint → Response → Middleware (reverse) → Client
```

### Request processing

1. **Middleware** process the request in order (CORS, auth, logging, etc.)
2. **Routing** matches the request to an endpoint
3. **Dependency injection** resolves the endpoint's dependencies
4. **The endpoint** executes and returns a response
5. **Middleware** process the response in reverse order
6. **The response** is sent to the client

### Concurrency

UltraF handles requests concurrently using async I/O. Async endpoints run concurrently, and
synchronous endpoints run in a thread pool to avoid blocking the event loop:

```python
# Async endpoint — runs concurrently
@app.get("/async")
async def async_endpoint():
    await asyncio.sleep(1)
    return {"mode": "async"}

# Sync endpoint — runs in a thread pool
@app.get("/sync")
def sync_endpoint():
    time.sleep(1)
    return {"mode": "sync"}
```

## Shutdown Phase

When the server stops (via signal, `stop`, or process termination), the shutdown phase:

1. Stops accepting new requests
2. Waits for in-flight requests to complete
3. Runs **lifespan shutdown hooks**
4. Closes database connections and resource pools
5. Stops background tasks and schedulers

### Graceful shutdown

UltraF supports graceful shutdown — it stops accepting new connections, finishes processing
in-flight requests, and runs shutdown hooks:

```python
@app.on_shutdown
async def shutdown():
    # Drain background tasks
    await task_queue.drain()
    # Close database connections
    await db.disconnect()
    print("Clean shutdown complete")
```

### Timeout configuration

```toml
# configs/app.toml
[server]
graceful_shutdown_timeout = 30  # Seconds to wait for in-flight requests
```

## Lifespan Hooks

Lifespan hooks are the primary mechanism for managing resources tied to the application's
lifetime.

### On startup

```python
@app.on_startup
async def on_startup():
    # Initialize resources
    await cache.connect()
    await db.migrate()
    await scheduler.start()
```

### On shutdown

```python
@app.on_shutdown
async def on_shutdown():
    # Clean up resources
    await scheduler.stop()
    await cache.disconnect()
    await db.disconnect()
```

### Multiple hooks

You can register multiple startup and shutdown hooks. They run in registration order for
startup and reverse order for shutdown:

```python
app.lifespan.on_startup(connect_database)
app.lifespan.on_startup(start_scheduler)
app.lifespan.on_startup(warm_cache)

# Shutdown runs in reverse: warm_cache → start_scheduler → connect_database
app.lifespan.on_shutdown(stop_scheduler)
app.lifespan.on_shutdown(disconnect_database)
```

### Hooks with dependencies

Lifespan hooks can use dependency injection to access configured resources:

```python
@app.on_startup
async def on_startup(db=inject(get_db)):
    await db.connect()
    await db.migrate()
```

## Resource Management

### Database connections

Database engines manage their own connection pools. They connect during startup and close during
shutdown automatically when configured via lifespan hooks. See [Database](database.md#engine-creation)
for engine setup.

### Background tasks

Background schedulers and workers start during startup and stop during shutdown:

```python
@app.on_startup
async def start_scheduler():
    scheduler.start()

@app.on_shutdown
async def stop_scheduler():
    await scheduler.stop()
```

See [Background Tasks](background-tasks.md) for the scheduler and worker lifecycle.

### Connection pools

For databases and external services, connection pools are managed by the underlying clients. Ensure
they're properly closed during shutdown:

```python
@app.on_shutdown
async def cleanup():
    await redis_pool.disconnect()
    await db_engine.dispose()
```

## Summary

- The lifecycle is **Create → Configure → Startup → Running → Shutdown**
- **Startup hooks** initialize resources before the server accepts traffic
- **Shutdown hooks** clean up resources and drain in-flight work
- **Graceful shutdown** finishes in-flight requests before stopping
- Hooks run in registration order for startup, reverse order for shutdown
- Use lifespan hooks for database connections, schedulers, and other resources
- Async endpoints run concurrently; sync endpoints run in a thread pool

See [Configuration](configuration.md) for settings loaded at creation, [Deployment](deployment.md) for production lifecycle management, and [Database](database.md) for connection lifecycle.
