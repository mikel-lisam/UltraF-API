"""HTTP-aware exceptions."""
from .base import UltraFException

class HTTPException(UltraFException):
    def __init__(self, status_code: int, detail: str | None = None, headers: dict | None = None) -> None:
        super().__init__(detail or f"HTTP {status_code}", status_code=status_code)
        self.status_code = status_code
        self.detail = detail or self.message
        self.headers = headers or {}

class NotFoundError(HTTPException):
    def __init__(self, detail: str = "Not Found") -> None:
        super().__init__(404, detail)

class UnauthorizedError(HTTPException):
    def __init__(self, detail: str = "Unauthorized") -> None:
        super().__init__(401, detail)

class ForbiddenError(HTTPException):
    def __init__(self, detail: str = "Forbidden") -> None:
        super().__init__(403, detail)
