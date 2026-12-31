"""Base exception types."""
class UltraFException(Exception):
    """Base class for framework exceptions."""
    status_code = 500

    def __init__(self, message: str = "", **details) -> None:
        super().__init__(message)
        self.message = message or self.__class__.__name__
        self.details = details

    def __str__(self) -> str:
        return self.message
