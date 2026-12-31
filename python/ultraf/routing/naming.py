"""Route naming utilities."""
def route_name(endpoint) -> str:
    return getattr(endpoint, "__name__", endpoint.__class__.__name__)

def unique_name(routes, name: str) -> str:
    names = {route.name for route in routes}
    if name not in names:
        return name
    index = 2
    while f"{name}_{index}" in names:
        index += 1
    return f"{name}_{index}"
