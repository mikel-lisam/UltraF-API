use std::collections::HashMap;

pub struct RateLimiter {
    pub limit: usize,
    pub requests: HashMap<String, usize>,
}

impl RateLimiter {
    pub fn new(limit: usize) -> Self {
        Self {
            limit,
            requests: HashMap::new(),
        }
    }
    pub fn allow(&mut self, key: &str) -> bool {
        let count = self.requests.entry(key.into()).or_insert(0);
        if *count >= self.limit {
            return false;
        }
        *count += 1;
        true
    }
}
