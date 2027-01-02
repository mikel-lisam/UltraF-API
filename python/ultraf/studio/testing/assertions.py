"""Assertion evaluation for Studio test runs."""
import contextlib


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
    # The Studio UI edits expected values as text, so a status assertion
    # arrives as "200" rather than 200.  Coerce the expected value to the
    # actual value's type when the shapes are obviously compatible instead
    # of failing every comparison on type alone.
    if isinstance(expected, str) and not isinstance(actual, str):
        if isinstance(actual, bool):
            if expected.strip().lower() in {"true", "false"}:
                expected = expected.strip().lower() == "true"
        elif isinstance(actual, int):
            with contextlib.suppress(ValueError):
                expected = int(expected.strip())
        elif isinstance(actual, float):
            with contextlib.suppress(ValueError):
                expected = float(expected.strip())
    try:
        if operator in {"contains", "includes"}:
            passed = actual is not None and expected in actual
        elif operator in {"not_equals", "ne"}:
            passed = actual != expected
        elif operator in {"greater_than", "gt"}:
            passed = actual is not None and actual > expected
        elif operator in {"less_than", "lt"}:
            passed = actual is not None and actual < expected
        else:
            passed = actual == expected
    except TypeError as exc:
        raise AssertionFailure(
            f"Cannot compare {actual!r} {operator} {expected!r}: {exc}"
        ) from exc
    if not passed:
        raise AssertionFailure(f"Expected {actual!r} {operator} {expected!r}")
    return True
