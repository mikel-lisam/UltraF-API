"""Repository facade for Studio storage."""
from .sqlite import StudioStore


class StudioRepository:
    def __init__(self, store: StudioStore | str = ":memory:") -> None:
        self.store = store if isinstance(store, StudioStore) else StudioStore(store)

    def __getattr__(self, name):
        return getattr(self.store, name)
