from contextlib import contextmanager


@contextmanager
def transaction(store):
    try:
        yield store.connection
        store.connection.commit()
    except Exception:
        store.connection.rollback()
        raise
