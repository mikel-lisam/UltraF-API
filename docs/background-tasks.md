# Background tasks

Use `BackgroundTasks` for work associated with a request, or the queue and worker abstractions for longer-running jobs.

```python
from ultraf.background import BackgroundTasks

tasks = BackgroundTasks()
tasks.add_task(send_email, "user@example.com")
await tasks.run()
```

The Go worker in `services/ultraf-worker` provides a separate supervised worker process.
