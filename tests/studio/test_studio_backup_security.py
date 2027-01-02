"""Backups can only be created/restored inside the server backups dir."""
from pathlib import Path

from ultraf.studio import StudioConfig, create_studio_app
from ultraf.testing import TestClient


def _client(tmp_path):
    app = create_studio_app(
        config=StudioConfig(
            storage_path=str(tmp_path / "studio.db"),
            authentication_required=False,
        )
    )
    return app, TestClient(app)


def test_backup_round_trip_restores_collections(tmp_path):
    app, client = _client(tmp_path)
    app.state.studio_store.save_collection({"name": "before", "requests": []})

    created = client.post("/studio/backups")
    assert created.status_code == 200
    backups_dir = tmp_path / "backups"
    assert list(backups_dir.glob("ultraf-studio-backup-*.db"))

    app.state.studio_store.delete_collection(
        app.state.studio_store.list_collections()[0]["id"]
    )
    assert app.state.studio_store.list_collections() == []

    restored = client.post("/studio/backups/restore", json={"name": "latest"})
    assert restored.status_code == 200
    names = [c["name"] for c in app.state.studio_store.list_collections()]
    assert names == ["before"]


def test_restore_refuses_paths_outside_backups_dir(tmp_path):
    _, client = _client(tmp_path)
    client.post("/studio/backups")  # ensure the directory exists
    for payload in ({"path": "/etc/passwd"}, {"name": "../../etc/passwd"}, {"name": "/tmp/x.db"}):
        response = client.post("/studio/backups/restore", json=payload)
        assert response.status_code == 404, payload


def test_restore_rejects_non_sqlite_files(tmp_path):
    _, client = _client(tmp_path)
    client.post("/studio/backups")
    evil = tmp_path / "backups" / "ultraf-studio-backup-evil.db"
    evil.write_text("this is not a database", encoding="utf-8")
    response = client.post(
        "/studio/backups/restore", json={"name": "ultraf-studio-backup-evil.db"}
    )
    assert response.status_code == 400


def test_export_does_not_write_fixed_tmp_file(tmp_path, monkeypatch):
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    _, client = _client(tmp_path)
    fixed = Path("/tmp/ultraf-studio-export.json")
    fixed.unlink(missing_ok=True)
    response = client.get("/studio/export")
    assert response.status_code == 200
    assert response.json()["format"] == "ultraf-studio-export"
    assert not fixed.exists()
