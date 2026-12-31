"""Optional AsyncSQLAlchemyIntegration integration."""
class AsyncSQLAlchemyIntegration:
    def __init__(self, connection=None, **kwargs) -> None:
        self.connection = connection
        self.options = kwargs

    def available(self) -> bool:
        try:
            __import__("sqlalchemy")
            return True
        except ImportError:
            return False
