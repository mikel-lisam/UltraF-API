"""Execution history operations."""
def list_history(store, limit: int = 100):
    return store.list_history(limit)

def add_history(store, result: dict) -> int:
    return store.add_history(result)
