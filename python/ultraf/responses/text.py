from .response import Response


class TextResponse(Response):
    media_type = "text/plain"

    def __init__(self, content: str = "", status_code: int = 200, headers=None, **kwargs) -> None:
        super().__init__(content, status_code=status_code, headers=headers, media_type=self.media_type, **kwargs)
        self.headers["content-type"] = "text/plain; charset=utf-8"
