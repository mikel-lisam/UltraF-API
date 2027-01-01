import logging

from ultraf.exceptions import HTTPException
from ultraf.responses import JSONResponse

from .base import BaseMiddleware

logger = logging.getLogger("ultraf.middleware.error_boundary")


class ErrorBoundaryMiddleware(BaseMiddleware):
    async def __call__(self, request, call_next):
        try:
            return await call_next(request)
        except HTTPException as exc:
            return JSONResponse({"detail": exc.detail}, status_code=exc.status_code, headers=exc.headers)
        except Exception:
            # Log the real error so production failures are not silently
            # masked by a generic 500 response.
            logger.exception(
                "Unhandled exception in request %s %s",
                getattr(request, "method", "?"),
                getattr(request, "path", "?"),
            )
            return JSONResponse({"detail": "Internal Server Error"}, status_code=500)
