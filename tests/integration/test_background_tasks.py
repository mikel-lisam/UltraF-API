import asyncio

from ultraf.background import BackgroundTasks


def test_background_tasks():
    async def scenario():
        tasks = BackgroundTasks()
        values = []
        async def add(value):
            values.append(value)
        tasks.add_task(add, 1)
        await tasks.run()
        assert values == [1]
    asyncio.run(scenario())
