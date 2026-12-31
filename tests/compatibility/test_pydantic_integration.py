from ultraf.integrations.pydantic import is_available, to_ultraf_model


def test_pydantic_integration_is_optional():
    if is_available():
        class Model:
            name: str
        assert to_ultraf_model(Model).__name__ == "Model"
    else:
        assert is_available() is False
