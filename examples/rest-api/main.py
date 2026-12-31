from ultraf import Application
from routes import router

app = Application(title="UltraF REST API")
app.include_router(router)

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app)
