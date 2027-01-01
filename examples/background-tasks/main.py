from ultraf import Application, Response
from ultraf.background import BackgroundTasks
from tasks import send_welcome_email, generate_report

app = Application(title="Background tasks example")

@app.post("/welcome", methods=["POST"])
async def welcome(request):
    data = await request.json()
    tasks = BackgroundTasks()
    tasks.add_task(send_welcome_email, data.get("email", "user@example.com"))
    # Attach tasks to the response so they run after the response is sent,
    # keeping the request-response cycle fast and non-blocking.
    return Response({"queued": True}, background=tasks)

@app.post("/reports", methods=["POST"])
async def report(request):
    data = await request.json()
    tasks = BackgroundTasks()
    tasks.add_task(generate_report, data.get("report_id", 1))
    return Response({"queued": True}, background=tasks)

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app)
