class DatabaseException(Exception):
    pass

class ConnectionError(DatabaseException):
    pass

class IntegrityError(DatabaseException):
    pass

class NotFoundError(DatabaseException):
    pass

class TransactionError(DatabaseException):
    pass
