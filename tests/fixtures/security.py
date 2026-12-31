import pytest
from ultraf.security import JWT, APIKeyManager, RateLimiter


@pytest.fixture
def api_keys():
    return APIKeyManager()

@pytest.fixture
def jwt():
    return JWT("test-secret")

@pytest.fixture
def rate_limiter():
    return RateLimiter(requests=2, window_seconds=60)
