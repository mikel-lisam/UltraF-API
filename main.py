"""Your first UltraF backend — a tiny "tasks" API.

Run it (from this folder):

    ultraf run main.py
    # or, equivalently:
    uvicorn main:app --reload --port 8000

Then try:

    curl http://127.0.0.1:8000/
    curl http://127.0.0.1:8000/tasks
    curl "http://127.0.0.1:8000/tasks?q=bug"
    curl http://127.0.0.1:8000/tasks/1
    curl -X POST http://127.0.0.1:8000/tasks \
         -H "Content-Type: application/json" \
         -d '{"title": "Ship v0.2.0", "done": false}'
    curl -X DELETE http://127.0.0.1:8000/tasks/1
    curl http://127.0.0.1:8000/health/live
"""
from ultraf import BaseModel, Field, NotFoundError, UltraF, status
from ultraf.studio import StudioConfig, create_studio_app


# 1) A declarative model. UltraF validates the incoming JSON body
#    against this shape and rejects anything that doesn't match.
class TaskCreate(BaseModel):
    title: str = Field(..., description="The task title")
    done: bool = False


# 2) In-memory store (swap for a database later — the routes stay the same).
_tasks: dict[int, dict] = {}
_next_id = 1


def _next() -> int:
    global _next_id
    _next_id += 1
    return _next_id - 1


# 3) Create the app. `UltraF` is the framework entry point.
app = UltraF(title="My First UltraF API", version="0.1.0")


# 4) Routes. `app.get("/")` decorates the function below it.
#    UltraF inspects the function's type hints to wire up:
#      - path params  -> {id} in the URL (auto-converted by annotation)
#      - query params -> by argument name
#      - request      -> injected if an arg is named `request`
@app.get("/")
def index():
    return {"message": "Hello from UltraF! 👋"}


@app.get("/tasks")
def list_tasks(q: str | None = None):
    """List tasks, optionally filtered by a case-insensitive query."""
    tasks = list(_tasks.values())
    if q:
        tasks = [t for t in tasks if q.lower() in t["title"].lower()]
    return {"tasks": tasks, "count": len(tasks)}


@app.get("/tasks/{id}")
def get_task(id: int):
    """Path param {id} is auto-converted to int (see the annotation)."""
    task = _tasks.get(id)
    if task is None:
        # UltraF's built-in exception maps to a 404 JSON response.
        raise NotFoundError(f"Task {id} not found")
    return task


@app.post("/tasks")
def create_task(payload: TaskCreate):
    """The JSON body is validated against TaskCreate automatically."""
    task = {"id": _next(), "title": payload.title, "done": payload.done}
    _tasks[task["id"]] = task
    return task, status.HTTP_201_CREATED


@app.delete("/tasks/{id}")
def delete_task(id: int):
    if id not in _tasks:
        raise NotFoundError(f"Task {id} not found")
    _tasks.pop(id)
    return {"deleted": id}


# 5) Wrap the app with the UltraF Studio. The Studio is served at /studio
#    on the same host:port. `authentication_required=False` is fine for
#    local dev — flip it to True (and set a secret_key) before exposing
#    the Studio beyond your machine.
app = create_studio_app(
    app,
    config=StudioConfig(
        enabled=True,
        authentication_required=False,
        storage_path="./var/studio.db",
    ),
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
