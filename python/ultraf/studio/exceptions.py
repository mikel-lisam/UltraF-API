from ultraf.exceptions import HTTPException, UltraFException, ValidationException


class StudioException(UltraFException):
    status_code = 400

class StudioNotFound(HTTPException):
    def __init__(self, resource: str = "Resource") -> None:
        super().__init__(404, f"{resource} not found")

class StudioPermissionDenied(HTTPException):
    def __init__(self, detail: str = "Permission denied") -> None:
        super().__init__(403, detail)

__all__ = ["StudioException", "StudioNotFound", "StudioPermissionDenied", "HTTPException", "ValidationException"]
