"""Studio storage quota enforcement."""
class StorageQuota:
    def __init__(self, max_items: int = 10000, max_bytes: int = 100 * 1024 * 1024) -> None:
        self.max_items = max_items
        self.max_bytes = max_bytes

    def check(self, item_count: int, byte_count: int) -> bool:
        if item_count > self.max_items or byte_count > self.max_bytes:
            from ..exceptions import StudioException
            raise StudioException("Studio storage quota exceeded")
        return True
