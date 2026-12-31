from concurrent.futures import ThreadPoolExecutor


def work(value):
    return value * value

def run():
    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(work, range(16)))
