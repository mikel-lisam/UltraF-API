import pytest
from ultraf.security import RequestLimits
from ultraf.exceptions import HTTPException

def test_request_limits():
    limits = RequestLimits(max_body_bytes=2)
    assert limits.check_body(b"ab")
    with pytest.raises(HTTPException):
        limits.check_body(b"abc")
