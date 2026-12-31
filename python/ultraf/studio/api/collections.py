"""Collection resource operations."""
from ..storage import StudioStore


def list_collections(store: StudioStore):
    return store.list_collections()

def get_collection(store: StudioStore, collection_id: str):
    return store.get_collection(collection_id)

def create_collection(store: StudioStore, data: dict):
    return store.save_collection(data)

def update_collection(store: StudioStore, collection_id: str, data: dict):
    data = dict(data)
    data["id"] = collection_id
    return store.save_collection(data)

def delete_collection(store: StudioStore, collection_id: str):
    return store.delete_collection(collection_id)
