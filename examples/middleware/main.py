from ultraf import Application
from ultraf.middleware import CORSMiddleware, RequestIDMiddleware
from middleware import RequestTimer

app = Application(title="Middleware example")
app.add_middleware(RequestIDMiddleware)
app.add_middleware(RequestTimer)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"])

@app.get("/")
def index():
    return {"message": "Middleware is active"}

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app)
