from routes import router
from ultraf import Application

app = Application(title="UltraF REST API")
app.include_router(router)

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app)
