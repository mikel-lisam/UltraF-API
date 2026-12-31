"""Preview runner: UltraF API server + Studio on 0.0.0.0:8000."""
import os

from ultraf import Application
from ultraf.studio import StudioConfig, create_studio_app

target_app = Application(title="Studio target")


@target_app.get("/api/hello")
def hello():
    return {"message": "Hello from the target application"}


@target_app.get("/api/items")
def items():
    return [{"id": 1, "name": "alpha"}, {"id": 2, "name": "beta"}]


studio_app = create_studio_app(
    target_app,
    config=StudioConfig(
        storage_path=os.environ.get("ULTRAF_STUDIO_DB", "./var/studio-preview.db"),
        authentication_required=False,
        host="0.0.0.0",
        port=8000,
    ),
)
app = studio_app

if __name__ == "__main__":
    from ultraf.server import run_sync

    run_sync(app, host="0.0.0.0", port=8000)
