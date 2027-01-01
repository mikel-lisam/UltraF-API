# Background Tasks

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Background tasks let you run work outside the request-response cycle — sending emails, processing
files, running scheduled jobs, and handling long-running operations without blocking the HTTP
response. UltraF provides a complete background processing system with a scheduler, worker,
retries, dead-letter queues, and monitoring.

## Table of Contents

- [Background Tasks Overview](#background-tasks-overview)
- [Quick Background Tasks](#quick-background-tasks)
- [The Scheduler](#the-scheduler)
- [The Worker](#the-worker)
- [Retries](#retries)
- [Dead-Letter Queues](#dead-letter-queues)
- [Task Monitoring](#task-monitoring)
- [Best Practices](#best-practices)

## Background Tasks Overview

The background system has four components:

| Component | Purpose |
| --- | --- |
| **Scheduler** | Registers and triggers tasks at specified times or intervals |
| **Worker** | Executes tasks in isolated processes |
| **Retries** | Re-runs failed tasks with configurable backoff |
| **Dead-letter queue** | Captures tasks that exhaust their retry budget |

```
Application → Scheduler → Task Queue → Worker → Task Execution
                                    ↓
                              Dead-Letter Queue (on failure)
```

## Quick Background Tasks

For simple fire-and-forget work, attach a `BackgroundTasks` collection to the response. Tasks
run **after** the response is sent, so the client doesn't wait for them:

```python
from ultraf import Application, Response
from ultraf.background import BackgroundTasks

def send_welcome_email(user_email: str):
    # This runs after the response is sent
    email_service.send(user_email, "Welcome!")

@app.post("/register")
async def register(request):
    data = await request.json()
    tasks = BackgroundTasks()
    tasks.add_task(send_welcome_email, data["email"])
    # Attach tasks so they execute after the response is sent.
    return Response({"created": True}, status_code=201, background=tasks)
```

Each task is **isolated**: if one task raises an exception, it is logged but the remaining
tasks still run, and the response is never affected.

## The `@task` Decorator

Mark a function as a background task with the `@task` decorator. The stored metadata is
consumed by the `Scheduler` when registering periodic jobs:

```python
from ultraf.background import task, get_task_options

@task(name="send-daily-report")
def send_daily_report():
    # ...

# Read the stored options (e.g. the task name)
print(get_task_options(send_daily_report))  # {"name": "send-daily-report"}
```

## The Scheduler

The scheduler registers tasks that run on a repeating interval:

```python
from ultraf.background.scheduler import Scheduler

scheduler = Scheduler()

# Run a function every 60 seconds. If the function was decorated with
# @task, the stored options (such as the name) are merged automatically.
scheduler.every(60, send_daily_report)
scheduler.every(300, sync_database)

# Startup / shutdown
await scheduler_start()
# ...
await scheduler.close()
```

A scheduled task that raises an exception is logged and retried on the next interval — a single
failure never kills the scheduled job.

### Starting the scheduler

```python
# Start the scheduler with the application
app.state.scheduler = scheduler
scheduler.start()

# Or run as a standalone service
scheduler.run()
```

### Scheduled task signature

```python
def send_daily_report():
    """A scheduled task function. Can be sync or async."""
    report = generate_report()
    email_service.send("admin@example.com", report)
```

## The Worker

The worker executes tasks in an **isolated process** to prevent one task's failure from
crashing the application:

```python
from ultraf.background.worker import Worker

worker = Worker(
    queue="default",          # Task queue name
    concurrency=4,            # Number of concurrent task workers
    max_retries=3,            # Max retry attempts
    retry_backoff=2.0,        # Exponential backoff base (seconds)
)

# Start the worker
worker.start()
```

### Running the worker as a service

The Go-based worker service (`services/ultraf-worker`) provides production-grade background
processing with full isolation:

```bash
# Run the Go worker
cd services/ultraf-worker
go run .
```

The worker connects to the same task queue and executes tasks independently of the web server.

## Retries

Failed tasks are retried with configurable exponential backoff:

```python
from ultraf.background.retries import retry

@retry(max_attempts=3, backoff=2.0, exceptions=(TimeoutError, ConnectionError))
def fetch_external_data():
    # This will be retried up to 3 times with exponential backoff
    return api.get("/data")
```

### Retry configuration

| Parameter | Description | Default |
| --- | --- | --- |
| `max_attempts` | Maximum number of retry attempts | `3` |
| `backoff` | Exponential backoff base (seconds) | `2.0` |
| `exceptions` | Exception types that trigger a retry | `(Exception,)` |

The backoff sequence: `2.0s → 4.0s → 8.0s` for 3 attempts with a backoff of 2.0.

## Dead-Letter Queues

Tasks that exhaust their retry budget are moved to a dead-letter queue for inspection:

```python
from ultraf.background.dead_letter import DeadLetterQueue

dlq = DeadLetterQueue(max_items=1000)

# Tasks that fail all retries are automatically moved here
worker = Worker(queue="default", dead_letter=dlq)

# Inspect failed tasks
failed = dlq.list()
for task in failed:
    print(f"Failed task: {task.name}, error: {task.error}, attempts: {task.attempts}")

# Retry a failed task manually
dlq.retry(task)
```

### Managing the dead-letter queue

```python
# Get stats
stats = dlq.stats()
# → {"total": 15, "pending": 3, "retried": 10, "discarded": 2}

# Discard a task permanently
dlq.discard(task)

# Clear all dead-lettered tasks
dlq.clear()
```

## Task Monitoring

The monitoring module tracks task execution statistics:

```python
from ultraf.background.monitoring import TaskMonitor

monitor = TaskMonitor()

# Wrap a task with monitoring
monitor.track("send-email", send_welcome_email)

# Get statistics
stats = monitor.stats("send-email")
# → {"completed": 150, "failed": 2, "avg_duration_ms": 23.4, "last_run": "..."}
```

### Monitoring all tasks

```python
# Get overall task statistics
overview = monitor.overview()
# → {
#     "total_tasks": 5,
#     "completed": 152,
#     "failed": 2,
#     "in_progress": 1,
#     "avg_duration_ms": 21.8
# }
```

## Best Practices

### Tasks should be idempotent

Since tasks may be retried, ensure they produce the same result regardless of how many times they
run:

```python
@retry(max_attempts=3)
def send_email(user_id: int):
    # Check if already sent to avoid duplicates
    if email_service.was_sent(user_id, "welcome"):
        return
    email_service.send_welcome(user_id)
```

### Keep tasks small and focused

Each task should do one thing. Chain tasks for complex workflows rather than creating monolithic
tasks:

```python
# Instead of one complex task
scheduler.recurring("process-orders", process_all_orders, interval=60)

# Chain smaller tasks
scheduler.recurring("validate-orders", validate_orders, interval=60)
scheduler.recurring("fulfill-orders", fulfill_orders, interval=60)
scheduler.recurring("notify-orders", notify_orders, interval=60)
```

### Handle task failures gracefully

Always let exceptions propagate so the retry system and dead-letter queue can handle them:

```python
@retry(max_attempts=3)
def process_payment(order_id: int):
    payment = payment_service.charge(order_id)
    if payment is None:
        raise PaymentFailedError("Charge was declined")
    # No try/except — let it propagate for retry/dead-letter handling
```

### Use the worker for long-running tasks

Background tasks attached to responses are best for quick work. For long-running operations,
use the scheduled worker:

```python
# Quick task (response-attached)
response.background = BackgroundTask(send_notification, user_id)

# Long-running task (scheduled)
scheduler.once("process-import", process_import, args=[file_id])
```

## Summary

- **Quick tasks** run after the response via `response.background`
- **Scheduler** registers one-time, recurring, and cron-style tasks
- **Worker** executes tasks in isolated processes for safety
- **Retries** handle transient failures with exponential backoff
- **Dead-letter queues** capture tasks that exhaust retries
- **Monitoring** tracks task completion, failure, and duration
- Keep tasks idempotent, small, and focused

See [Deployment](deployment.md) for running the background worker in production, and [Configuration](configuration.md) for worker configuration.
