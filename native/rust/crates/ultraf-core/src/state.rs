use std::collections::HashMap;
use std::sync::{Arc, RwLock};

#[derive(Clone, Default)]
pub struct State {
    values: Arc<RwLock<HashMap<String, String>>>,
}

impl State {
    pub fn new() -> Self {
        Self::default()
    }
    pub fn set(&self, key: impl Into<String>, value: impl Into<String>) {
        self.values
            .write()
            .expect("state lock")
            .insert(key.into(), value.into());
    }
    pub fn get(&self, key: &str) -> Option<String> {
        self.values.read().expect("state lock").get(key).cloned()
    }
    pub fn remove(&self, key: &str) -> Option<String> {
        self.values.write().expect("state lock").remove(key)
    }
}
