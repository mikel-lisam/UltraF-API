"""WebSocket response value object."""
from .response import Response


class WebSocketResponse(Response):
    def __init__(self, content: str = "", status_code: int = 200, headers=None) -> None:
        super().__init__(content, status_code=status_code, headers=headers, media_type="text/plain")
