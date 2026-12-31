from .logger import get_logger


async def log_request(request, response, logger=None) -> None:
    logger = logger or get_logger("ultraf.requests")
    logger.info("request", extra={"method": request.method, "path": request.path,
                                  "status": response.status_code})
