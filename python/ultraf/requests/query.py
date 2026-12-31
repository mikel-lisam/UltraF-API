"""Query parameter container."""
from urllib.parse import parse_qs

class QueryParams(dict):
    def __init__(self, value="") -> None:
        if isinstance(value, str):
            value = parse_qs(value.lstrip("?"), keep_blank_values=True)
        super().__init__()
        for key, values in dict(value).items():
            self[key] = values[-1] if isinstance(values, list) else values

    def get_list(self, key: str) -> list:
        value = self.get(key, [])
        return value if isinstance(value, list) else [value]
