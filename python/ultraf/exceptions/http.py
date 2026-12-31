"""HTTP-aware exceptions and the specification's ``HTTP`` namespace."""
from __future__ import annotations

from .base import UltraFException


class HTTPException(UltraFException):
    def __init__(self, status_code: int = 500, detail: str | None = None, headers: dict | None = None) -> None:
        super().__init__(detail or f"HTTP {status_code}", status_code=status_code)
        self.status_code = int(status_code)
        self.detail = detail or self.message
        self.headers = headers or {}


class BadRequestError(HTTPException):
    def __init__(self, detail: str = "Bad Request") -> None:
        super().__init__(400, detail)


class UnauthorizedError(HTTPException):
    def __init__(self, detail: str = "Unauthorized") -> None:
        super().__init__(401, detail)


class ForbiddenError(HTTPException):
    def __init__(self, detail: str = "Forbidden") -> None:
        super().__init__(403, detail)


class NotFoundError(HTTPException):
    def __init__(self, detail: str = "Not Found") -> None:
        super().__init__(404, detail)


class MethodNotAllowedError(HTTPException):
    def __init__(self, detail: str = "Method Not Allowed") -> None:
        super().__init__(405, detail)


class ConflictError(HTTPException):
    def __init__(self, detail: str = "Conflict") -> None:
        super().__init__(409, detail)


class UnprocessableEntityError(HTTPException):
    def __init__(self, detail: str = "Unprocessable Entity") -> None:
        super().__init__(422, detail)


class TooManyRequestsError(HTTPException):
    def __init__(self, detail: str = "Too Many Requests") -> None:
        super().__init__(429, detail)


class InternalServerError(HTTPException):
    def __init__(self, detail: str = "Internal Server Error") -> None:
        super().__init__(500, detail)


class HTTP:
    """Namespace for concise, specification-compatible exceptions.

    For example, ``raise HTTP.NotFound("Student not found")``.
    """

    BadRequest = BadRequestError
    Unauthorized = UnauthorizedError
    Forbidden = ForbiddenError
    NotFound = NotFoundError
    MethodNotAllowed = MethodNotAllowedError
    Conflict = ConflictError
    UnprocessableEntity = UnprocessableEntityError
    TooManyRequests = TooManyRequestsError
    InternalServerError = InternalServerError


__all__ = [
    "HTTPException", "HTTP", "BadRequestError", "UnauthorizedError", "ForbiddenError",
    "NotFoundError", "MethodNotAllowedError", "ConflictError", "UnprocessableEntityError",
    "TooManyRequestsError", "InternalServerError",
]
