"""Consistent exception payload formatting."""
def format_exception(exc: Exception) -> dict:
    return {
        "type": exc.__class__.__name__,
        "message": str(exc),
        "details": getattr(exc, "details", {}),
    }
