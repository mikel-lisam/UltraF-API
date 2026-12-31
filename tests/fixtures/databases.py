import pytest
from ultraf.database import Engine


@pytest.fixture
def database():
    engine = Engine("sqlite:///:memory:")
    connection = engine.connect()
    yield connection
    connection.raw.close()
