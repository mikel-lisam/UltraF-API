"""Tests for background task error isolation and the @task decorator."""
import asyncio

from ultraf import Application, Response
from ultraf.background import BackgroundTasks, get_task_options, task
from ultraf.testing import TestClient


def test_background_tasks_isolate_failures():
    """A failing task does not abort remaining tasks or raise."""
    results = []

    def good_one():
        results.append("one")

    def bad_one():
        raise RuntimeError("boom")

    def good_two():
        results.append("two")

    tasks = BackgroundTasks()
    tasks.add_task(good_one)
    tasks.add_task(bad_one)
    tasks.add_task(good_two)

    asyncio.run(tasks.run())

    assert results == ["one", "two"]


def test_background_tasks_run_after_response():
    """Attached background tasks execute after the response is returned."""
    app = Application()
    ran = []

    def send_email(email):
        ran.append(email)

    @app.post("/register")
    async def register(request):
        tasks = BackgroundTasks()
        tasks.add_task(send_email, "user@example.com")
        return Response({"created": True}, background=tasks)

    client = TestClient(app)
    try:
        response = client.post("/register")
        assert response.status_code == 200
        # The task runs after the response is sent; the test client awaits
        # background tasks before returning, so it should have executed.
        assert ran == ["user@example.com"]
    finally:
        client.close()


def test_task_decorator_stores_options():
    @task(name="my-task")
    def my_task():
        pass

    options = get_task_options(my_task)
    assert options == {"name": "my-task"}


def test_task_decorator_no_options():
    @task()
    def plain_task():
        pass

    assert get_task_options(plain_task) == {}


def test_task_metadata_not_passed_as_kwargs():
    """Scheduler consumes the name; it is not forwarded as a call argument."""
    import inspect

    from ultraf.background.scheduler import Scheduler

    received = {}

    @task(name="scheduled")
    def my_task(a):
        received["a"] = a

    schedule = Scheduler()
    # every() creates a coroutine; just verify it builds without error.
    async def run_once():
        task_obj = schedule.every(0.01, my_task, 42)
        await asyncio.sleep(0.05)
        task_obj.cancel()
        await asyncio.gather(task_obj, return_exceptions=True)
        await schedule.close()

    asyncio.run(run_once())
    assert received["a"] == 42
