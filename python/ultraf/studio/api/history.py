"""Execution history operations."""
def list_history(store, limit: int = 100) -> list[dict]:
    return list(store.list_history(limit))

def add_history(store, result: dict) -> int:
    return int(store.add_history(result))
