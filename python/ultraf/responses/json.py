"""JSON responses."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ultraf.serialization import json_dumps

from .response import _UNSET, Response


class JSONResponse(Response):
    media_type = "application/json"

    def __init__(
        self,
        content: Any = None,
        status_code: int = 200,
        headers: Mapping[str, str] | None = None,
        data: Any = _UNSET,
        **dumps_kwargs: Any,
    ) -> None:
        if data is not _UNSET:
            if content is not None:
                raise TypeError("Specify either content or data, not both")
            content = data
        self.content = content
        body = json_dumps(content, ensure_ascii=False, **dumps_kwargs).encode("utf-8")
        super().__init__(body, status_code=status_code, headers=headers, media_type=self.media_type)
        if status_code not in {204, 304}:
            self.headers["content-type"] = "application/json"


__all__ = ["JSONResponse"]
