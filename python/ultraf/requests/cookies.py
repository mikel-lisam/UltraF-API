"""Cookie parsing and serialization."""
from http.cookies import SimpleCookie


def parse_cookies(header: str | None) -> dict[str, str]:
    cookie = SimpleCookie()
    cookie.load(header or "")
    return {key: morsel.value for key, morsel in cookie.items()}

def serialize_cookie(key: str, value: str, **attributes) -> str:
    cookie = SimpleCookie()
    cookie[key] = value
    for name, attr in attributes.items():
        if attr is True:
            cookie[key][name.replace("_", "-")] = True
        elif attr is not None:
            cookie[key][name.replace("_", "-")] = attr
    return cookie.output(header="").strip()
