"""Registry mapping exception classes to handlers."""
class ExceptionRegistry:
    def __init__(self) -> None:
        self._handlers: dict[type, object] = {}

    def register(self, exception_type, handler):
        self._handlers[exception_type] = handler
        return handler

    def get(self, exception_type):
        for cls in exception_type.__mro__:
            if cls in self._handlers:
                return self._handlers[cls]
        return None

    def clear(self) -> None:
        self._handlers.clear()
