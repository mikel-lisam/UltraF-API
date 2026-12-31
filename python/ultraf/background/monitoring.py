from ultraf.observability.metrics import metrics


def task_started(name: str) -> None:
    metrics.increment("background_tasks_started", labels={"task": name})

def task_finished(name: str) -> None:
    metrics.increment("background_tasks_finished", labels={"task": name})

def task_failed(name: str) -> None:
    metrics.increment("background_tasks_failed", labels={"task": name})
