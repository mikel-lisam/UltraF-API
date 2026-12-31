"""Server-sent event parsing helpers."""
def parse_events(content: str) -> list[dict]:
    events = []
    current: dict[str, str] = {}
    for line in content.splitlines() + [""]:
        if not line:
            if current:
                events.append(current)
                current = {}
            continue
        if line.startswith(":"):
            continue
        key, _, value = line.partition(":")
        current[key] = value.lstrip()
    return events
