"""JSON and model serialization fail predictably on invalid values."""
from datetime import datetime, timezone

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
        created_at=datetime(2026, 1, 2, tzinfo=timezone.utc),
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
