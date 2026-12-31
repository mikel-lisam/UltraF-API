import gzip

from .base import BaseMiddleware


class CompressionMiddleware(BaseMiddleware):
    def __init__(self, minimum_size: int = 500, app=None) -> None:
        super().__init__(app)
        self.minimum_size = minimum_size

    async def __call__(self, request, call_next):
        response = await call_next(request)
        if (len(response.body) >= self.minimum_size and "gzip" in request.headers.get("accept-encoding", "")
                and not response.headers.get("content-encoding")):
            response.body = gzip.compress(response.body)
            response.headers["content-encoding"] = "gzip"
            response.headers["content-length"] = str(len(response.body))
            response.headers["vary"] = "accept-encoding"
        return response
