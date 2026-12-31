"""JSON responses."""
import json
from typing import Any, Mapping
from .response import Response

class JSONResponse(Response):
    media_type = "application/json"

    def __init__(self, content: Any = None, status_code: int = 200,
                 headers: Mapping[str, str] | None = None, **dumps_kwargs) -> None:
        self.content = content
        body = json.dumps(content, ensure_ascii=False, **dumps_kwargs).encode("utf-8")
        super().__init__(body, status_code=status_code, headers=headers, media_type=self.media_type)
        self.headers["content-type"] = "application/json"
