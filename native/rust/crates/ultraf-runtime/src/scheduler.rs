use std::time::Duration;

#[derive(Debug, Clone)]
pub struct Schedule {
    pub interval: Duration,
    pub name: String,
}

impl Schedule {
    pub fn every(interval: Duration, name: impl Into<String>) -> Self {
        Self {
            interval,
            name: name.into(),
        }
    }
}
