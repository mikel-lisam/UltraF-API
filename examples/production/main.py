from config import settings
from ultraf import Application
from ultraf.middleware import RequestIDMiddleware, SecurityHeadersMiddleware

app = Application(title=settings.app_name, debug=settings.debug)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(SecurityHeadersMiddleware)

@app.get("/")
def index():
    return {"service": settings.app_name, "status": "ok"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/health/ready")
def ready():
    return {"status": "ready"}

@app.get("/health/live")
def live():
    return {"status": "alive"}

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app, settings.host, settings.port)
