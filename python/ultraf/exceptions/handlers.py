"""Exception to response conversion helpers."""
from ultraf.responses.json import JSONResponse

from .base import UltraFException
from .http import HTTPException


async def http_exception_handler(request, exc: HTTPException) -> JSONResponse:
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code, headers=exc.headers)

async def validation_exception_handler(request, exc: UltraFException) -> JSONResponse:
    return JSONResponse({"detail": getattr(exc, "errors", str(exc))}, status_code=exc.status_code)

async def unhandled_exception_handler(request, exc: Exception) -> JSONResponse:
    return JSONResponse({"detail": "Internal Server Error"}, status_code=500)
