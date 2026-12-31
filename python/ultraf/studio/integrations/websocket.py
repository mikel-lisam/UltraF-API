"""WebSocket message conversion helpers."""
import json


def encode_message(message) -> str:
    return message if isinstance(message, str) else json.dumps(message)

def decode_message(message: str):
    try:
        return json.loads(message)
    except json.JSONDecodeError:
        return message
