"""Saved request operations."""
from ..storage import StudioStore


def list_requests(store: StudioStore, collection_id: str | None = None):
    return store.list_requests(collection_id)

def get_request(store: StudioStore, request_id: str):
    return store.get_request(request_id)

def save_request(store: StudioStore, data: dict):
    return store.save_request(data)

def delete_request(store: StudioStore, request_id: str):
    return store.delete_request(request_id)
