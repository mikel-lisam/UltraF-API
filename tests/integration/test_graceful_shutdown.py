import asyncio

from ultraf import Application


def test_shutdown_hooks():
    async def scenario():
        app = Application()
        values = []
        @app.on_event("shutdown")
        def shutdown():
            values.append(True)
        await app.startup()
        await app.shutdown()
        assert values == [True]
    asyncio.run(scenario())
