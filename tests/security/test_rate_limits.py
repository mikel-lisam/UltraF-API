from ultraf.security import RateLimiter

def test_rate_limiter():
    limiter = RateLimiter(requests=2)
    assert limiter.allow("client")
    assert limiter.allow("client")
    assert not limiter.allow("client")
