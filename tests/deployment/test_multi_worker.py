from ultraf.server.workers import WorkerPool


def test_worker_pool_defaults():
    pool = WorkerPool(workers=2)
    assert pool.workers == 2
    assert pool.processes == []
