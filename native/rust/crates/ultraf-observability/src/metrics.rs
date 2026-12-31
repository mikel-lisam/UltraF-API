use std::collections::HashMap;
use std::sync::{Arc, Mutex};

#[derive(Clone, Default)]
pub struct Metrics {
    values: Arc<Mutex<HashMap<String, f64>>>,
}

impl Metrics {
    pub fn increment(&self, name: &str, value: f64) {
        *self
            .values
            .lock()
            .expect("metrics")
            .entry(name.into())
            .or_insert(0.0) += value;
    }
    pub fn get(&self, name: &str) -> Option<f64> {
        self.values.lock().expect("metrics").get(name).copied()
    }
}
