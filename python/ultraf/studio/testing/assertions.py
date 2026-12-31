"""Assertion evaluation for Studio test runs."""

class AssertionFailure(AssertionError):
    pass

def _get_path(value, path: str):
    current = value
    for part in path.replace("$.", "").split(".") if path else []:
        if not part:
            continue
        if isinstance(current, dict) and part in current:
            current = current[part]
        elif isinstance(current, list) and part.isdigit() and int(part) < len(current):
            current = current[int(part)]
        else:
            raise AssertionFailure(f"Path not found: {path}")
    return current

def evaluate(assertion: dict | object, response) -> bool:
    if not isinstance(assertion, dict):
        converter = getattr(assertion, "to_dict", None)
        assertion = converter() if callable(converter) else {}
    kind = assertion.get("type", "status")
    expected = assertion.get("expected")
    operator = assertion.get("operator", "equals")
    if kind == "status":
        actual = response.status_code
    elif kind == "header":
        actual = response.headers.get(assertion.get("path", assertion.get("name", "")).lower())
    elif kind in {"json", "body", "json_path"}:
        try:
            actual = response.json()
        except Exception:
            actual = response.text
        if kind == "json_path" or assertion.get("path"):
            actual = _get_path(actual, assertion.get("path", ""))
    elif kind == "text":
        actual = response.text
    else:
        raise AssertionFailure(f"Unknown assertion type: {kind}")
    if operator in {"contains", "includes"}:
        passed = expected in actual
    elif operator in {"not_equals", "ne"}:
        passed = actual != expected
    elif operator in {"greater_than", "gt"}:
        passed = actual > expected
    elif operator in {"less_than", "lt"}:
        passed = actual < expected
    else:
        passed = actual == expected
    if not passed:
        raise AssertionFailure(f"Expected {actual!r} {operator} {expected!r}")
    return True
