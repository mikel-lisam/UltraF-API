import pytest
from ultraf.exceptions import ValidationException
from ultraf.models import BaseModel, Field


class User(BaseModel):
    name: str
    age: int = 18
    tags: list[str] = Field(default_factory=list)

def test_model_defaults_and_dump():
    user = User(name="Ada")
    assert user.age == 18
    assert user.tags == []
    assert user.model_dump()["name"] == "Ada"

def test_model_validation():
    with pytest.raises(ValidationException):
        User()
    assert User.model_validate({"name": "Grace"}).name == "Grace"
