from ultraf.exceptions import HTTPException
from ultraf.responses import JSONResponse

from .base import BaseMiddleware


class ErrorBoundaryMiddleware(BaseMiddleware):
    async def __call__(self, request, call_next):
        try:
            return await call_next(request)
        except HTTPException as exc:
            return JSONResponse({"detail": exc.detail}, status_code=exc.status_code, headers=exc.headers)
        except Exception:
            return JSONResponse({"detail": "Internal Server Error"}, status_code=500)
