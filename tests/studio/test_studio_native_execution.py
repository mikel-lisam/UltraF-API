import asyncio

from ultraf import Application
from ultraf.studio.execution import NativeExecutor


def test_native_execution():
    async def scenario():
        app = Application()
        @app.get("/hello")
        def hello():
            return {"hello": "world"}
        result = await NativeExecutor(app).execute({"method": "GET", "url": "/hello"})
        assert result.status_code == 200
        assert result.json() == {"hello": "world"}
    asyncio.run(scenario())
