import inspect


async def run_cleanup(value) -> None:
    if hasattr(value, "aclose"):
        await value.aclose()
    elif hasattr(value, "close"):
        result = value.close()
        if inspect.isawaitable(result):
            await result
