import uuid

from .base import BaseMiddleware


class RequestIDMiddleware(BaseMiddleware):
    def __init__(self, header: str = "x-request-id", app=None) -> None:
        super().__init__(app)
        self.header = header

    async def __call__(self, request, call_next):
        request.state["request_id"] = request.headers.get(self.header) or str(uuid.uuid4())
        response = await call_next(request)
        response.headers[self.header] = request.state["request_id"]
        return response
