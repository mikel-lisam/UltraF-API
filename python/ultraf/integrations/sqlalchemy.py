"""Optional SQLAlchemy integration."""
def is_available() -> bool:
    try:
        import importlib.util
        return importlib.util.find_spec("sqlalchemy") is not None
    except ImportError:
        return False

def engine_from_url(url: str, **kwargs):
    import importlib
    sqlalchemy = importlib.import_module("sqlalchemy")
    return sqlalchemy.create_engine(url, **kwargs)
