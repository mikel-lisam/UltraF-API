from ultraf.studio.storage import StudioStore

def test_store_crud():
    store = StudioStore(":memory:")
    collection = store.save_collection({"name": "one"})
    assert store.get_collection(collection["id"])["name"] == "one"
    assert store.delete_collection(collection["id"])
    assert store.get_collection(collection["id"]) is None
    store.close()
