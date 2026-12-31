"""WebSocket test message container."""
from dataclasses import dataclass
from typing import Any


@dataclass
class WebSocketMessage:
    type: str
    data: Any = None
