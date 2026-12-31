"""Studio test resource operations."""
from ..storage import StudioStore
from ..testing import TestRunner


def list_tests(store: StudioStore):
    return store.list_tests()

def get_test(store: StudioStore, test_id: str):
    return store.get_test(test_id)

def save_test(store: StudioStore, data: dict):
    return store.save_test(data)

def delete_test(store: StudioStore, test_id: str):
    return store.delete_test(test_id)

async def run_test(store: StudioStore, test_id: str, runner: TestRunner):
    test = store.get_test(test_id)
    if test is None:
        return None
    return await runner.run(test)
