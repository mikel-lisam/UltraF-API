use ultraf_security::rate_limit::RateLimiter;

#[test]
fn rate_limiter_enforces_limit() {
    let mut limiter = RateLimiter::new(1);
    assert!(limiter.allow("client"));
    assert!(!limiter.allow("client"));
}
