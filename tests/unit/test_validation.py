import pytest
from ultraf.exceptions import ValidationException
from ultraf.models import BaseModel
from ultraf.security import hash_password, verify_password


class Item(BaseModel):
    name: str

def test_required_fields():
    with pytest.raises(ValidationException):
        Item()

def test_password_hashing():
    encoded = hash_password("secret")
    assert verify_password("secret", encoded)
    assert not verify_password("wrong", encoded)
