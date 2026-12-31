"""Environment resource operations."""
from ..storage import StudioStore


def list_environments(store: StudioStore):
    return store.list_environments()

def get_environment(store: StudioStore, environment_id: str):
    return store.get_environment(environment_id)

def create_environment(store: StudioStore, data: dict):
    return store.save_environment(data)

def update_environment(store: StudioStore, environment_id: str, data: dict):
    data = dict(data)
    data["id"] = environment_id
    return store.save_environment(data)

def delete_environment(store: StudioStore, environment_id: str):
    return store.delete_environment(environment_id)
