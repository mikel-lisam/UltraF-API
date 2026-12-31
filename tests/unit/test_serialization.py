"""JSON and model serialization fail predictably on invalid values."""
from datetime import UTC, datetime

import pytest
from ultraf import JSONResponse, Model
from ultraf.serialization import json_dumps


class Child(Model):
    name: str


class Parent(Model):
    child: Child
    created_at: datetime


def test_model_dump_recurses_through_nested_values():
    value = Parent(
        child=Child(name="Ada"),
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )
    assert value.model_dump() == {
        "child": {"name": "Ada"},
        "created_at": "2026-01-02T00:00:00+00:00",
    }


def test_non_json_values_and_non_finite_numbers_are_rejected():
    with pytest.raises(TypeError):
        json_dumps(object())
    with pytest.raises(ValueError):
        JSONResponse(float("nan"))


def test_secret_str_is_masked_in_json():
    from ultraf.security.secrets import SecretStr
    from ultraf.serialization import to_jsonable

    assert to_jsonable(SecretStr("sk-live-123456")) == "***********"


def test_secret_str_model_field_is_masked_in_response():
    from ultraf import Application
    from ultraf.security.secrets import SecretStr
    from ultraf.testing import AsyncClient

    class Config(Model):
        api_key: SecretStr

    app = Application()

    @app.get("/config")
    def config():
        return Config(api_key=SecretStr("sk-live-123456"))

    async def check():
        async with AsyncClient(app) as client:
            response = await client.get("/config")
        assert response.status_code == 200
        assert b"sk-live-123456" not in response.body
        assert response.json() == {"api_key": "***********"}

    import asyncio

    asyncio.run(check())
