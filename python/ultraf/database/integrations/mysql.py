"""Optional MySQLIntegration integration."""
class MySQLIntegration:
    def __init__(self, connection=None, **kwargs) -> None:
        self.connection = connection
        self.options = kwargs

    def available(self) -> bool:
        try:
            __import__("mysql")
            return True
        except ImportError:
            return False
