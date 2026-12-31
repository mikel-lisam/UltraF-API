from ultraf.studio.storage import StudioStore
from ultraf.studio.storage.backups import StudioBackups


def test_backup_file(tmp_path):
    store = StudioStore(":memory:")
    store.save_collection({"name": "backup"})
    destination = tmp_path / "studio.db"
    StudioBackups(store).create(destination)
    assert destination.exists()
    store.close()
