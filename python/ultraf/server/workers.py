"""Worker process management helpers."""
import multiprocessing


class WorkerPool:
    def __init__(self, workers: int = 1, target=None) -> None:
        self.workers = workers
        self.target = target
        self.processes: list[multiprocessing.Process] = []

    def start(self) -> None:
        if self.target is None:
            return
        for _ in range(self.workers):
            process = multiprocessing.Process(target=self.target)
            process.start()
            self.processes.append(process)

    def join(self) -> None:
        for process in self.processes:
            process.join()

    def terminate(self) -> None:
        for process in self.processes:
            if process.is_alive():
                process.terminate()
        # Reap terminated children so they do not linger as zombies.
        for process in self.processes:
            process.join(timeout=5)
        self.processes = [process for process in self.processes if process.is_alive()]
