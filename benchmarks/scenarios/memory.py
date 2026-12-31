import tracemalloc


def run():
    tracemalloc.start()
    value = [{"index": index, "value": str(index)} for index in range(100)]
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return len(value), current, peak
