import pytest
from ultraf.models import BaseModel
from ultraf.exceptions import ValidationException
from ultraf.security import verify_password, hash_password

class Item(BaseModel):
    name: str

def test_required_fields():
    with pytest.raises(ValidationException):
        Item()

def test_password_hashing():
    encoded = hash_password("secret")
    assert verify_password("secret", encoded)
    assert not verify_password("wrong", encoded)
