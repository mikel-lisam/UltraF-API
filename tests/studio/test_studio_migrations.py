from ultraf.studio.storage import StudioStore
from ultraf.studio.storage.migrations import StudioMigrations


def test_migrations_are_idempotent():
    store = StudioStore(":memory:")
    StudioMigrations(store).migrate()
    StudioMigrations(store).migrate()
    assert store.list_collections() == []
    store.close()
