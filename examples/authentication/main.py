from routes import router
from ultraf import Application

app = Application(title="Authentication example")
app.include_router(router)

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app)
