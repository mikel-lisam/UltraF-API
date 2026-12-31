import pytest
from ultraf.studio.storage import StudioStore


def test_store_crud():
    store = StudioStore(":memory:")
    collection = store.save_collection({"name": "one"})
    assert store.get_collection(collection["id"])["name"] == "one"
    assert store.delete_collection(collection["id"])
    assert store.get_collection(collection["id"]) is None
    store.close()


def test_store_purges_old_history(tmp_path):
    from ultraf.studio.storage import StudioStore

    store = StudioStore(str(tmp_path / "db.sqlite"), max_history=2)
    for i in range(5):
        store.add_history({"run": i})
    history = store.list_history(limit=10)
    # Only the newest entries within the cap survive.
    assert len(history) == 2
    assert history[0]["run"] == 4
    assert history[1]["run"] == 3
    store.close()


def test_store_purges_history_older_than_retention(tmp_path):
    from ultraf.studio.storage import StudioStore

    store = StudioStore(str(tmp_path / "db.sqlite"))
    store.add_history({"run": "old"})
    store.add_history({"run": "new"})
    # Backdate the first entry beyond the 30-day default retention window.
    with store._lock:
        store.connection.execute(
            "UPDATE history SET created_at = '2000-01-01 00:00:00' "
            "WHERE id = (SELECT MIN(id) FROM history)"
        )
        store.connection.commit()
    store._enforce_retention()
    history = store.list_history(limit=10)
    assert [entry["run"] for entry in history] == ["new"]
    store.close()


def test_backups_are_atomic(tmp_path, monkeypatch):
    import os

    from ultraf.studio.storage import StudioBackups, StudioStore

    store = StudioStore(str(tmp_path / "db.sqlite"))
    store.save_collection({"name": "one"})

    backups = StudioBackups(store)

    def failing_replace(*args, **kwargs):
        raise OSError("simulated mid-copy failure")

    monkeypatch.setattr(os, "replace", failing_replace)
    with pytest.raises(OSError, match="simulated mid-copy failure"):
        backups.create(str(tmp_path / "backup.sqlite"))
    # No partial backup file remains at the destination.
    assert not (tmp_path / "backup.sqlite").exists()
    assert not list(tmp_path.glob("backup.sqlite.tmp"))
    store.close()
