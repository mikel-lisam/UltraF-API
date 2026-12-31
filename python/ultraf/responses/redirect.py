from .response import Response


class RedirectResponse(Response):
    def __init__(self, url: str, status_code: int = 307, headers=None) -> None:
        super().__init__(b"", status_code=status_code, headers=headers, media_type=None)
        self.headers["location"] = url
        self.headers["content-length"] = "0"
