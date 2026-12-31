"""Studio schema migrations."""
from .schema import SCHEMA


class StudioMigrations:
    def __init__(self, store) -> None:
        self.store = store

    def migrate(self) -> None:
        self.store.connection.executescript(SCHEMA)
        self.store.connection.commit()
