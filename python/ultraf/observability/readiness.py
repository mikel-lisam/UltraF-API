from .health import health


async def readiness() -> dict:
    result = await health.run()
    result["status"] = "ready" if result["status"] == "ok" else "not_ready"
    return result
