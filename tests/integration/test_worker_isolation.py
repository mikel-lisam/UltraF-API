import asyncio

from ultraf.background import Queue, Worker


def test_worker_processes_queue_items():
    async def scenario():
        queue = Queue()
        values = []
        async def handler(item):
            values.append(item)
        worker = Worker(queue, handler)
        task = asyncio.create_task(worker.run())
        await queue.put(1)
        await queue.put(2)
        await asyncio.sleep(0.01)
        await worker.stop()
        await asyncio.gather(task, return_exceptions=True)
        assert values == [1, 2]
    asyncio.run(scenario())
