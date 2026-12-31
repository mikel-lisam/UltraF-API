"""Query parameter container with repeated-value support."""
from urllib.parse import parse_qsl


class QueryParams(dict):
    def __init__(self, value="") -> None:
        self._lists: dict[str, list] = {}
        if isinstance(value, str):
            pairs = parse_qsl(value.lstrip("?"), keep_blank_values=True)
        elif hasattr(value, "multi_items"):
            pairs = list(value.multi_items())
        elif hasattr(value, "items"):
            pairs = []
            for key, item in value.items():
                values = item if isinstance(item, (list, tuple)) else [item]
                pairs.extend((key, entry) for entry in values)
        else:
            pairs = list(value or [])
        super().__init__()
        for key, item in pairs:
            key = str(key)
            values = item if isinstance(item, (list, tuple)) else [item]
            self._lists.setdefault(key, []).extend(values)
            super().__setitem__(key, self._lists[key][-1] if self._lists[key] else "")

    def __setitem__(self, key, value) -> None:
        key = str(key)
        values = value if isinstance(value, (list, tuple)) else [value]
        self._lists[key] = list(values)
        super().__setitem__(key, values[-1] if values else "")

    def get_list(self, key: str) -> list:
        if key in self._lists:
            return list(self._lists[key])
        value = self.get(key, [])
        return value if isinstance(value, list) else [value]

    def multi_items(self):
        for key, values in self._lists.items():
            for value in values:
                yield key, value


__all__ = ["QueryParams"]
