from ultraf.logging.redaction import redact


def redact_execution_result(result: dict) -> dict:
    result = dict(result)
    result["headers"] = redact(result.get("headers", {}))
    return result

__all__ = ["redact_execution_result", "redact"]
