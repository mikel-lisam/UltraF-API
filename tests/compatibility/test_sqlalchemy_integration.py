from ultraf.integrations.sqlalchemy import is_available


def test_sqlalchemy_integration_is_optional():
    assert isinstance(is_available(), bool)
