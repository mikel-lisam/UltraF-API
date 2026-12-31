from ultraf import Application
from ultraf.studio import create_studio_app
from studio_config import studio_config

target_app = Application(title="Studio target")

@target_app.get("/api/hello")
def hello():
    return {"message": "Hello from the target application"}

studio_app = create_studio_app(target_app, config=studio_config)
app = studio_app

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app)
