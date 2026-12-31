use std::collections::HashMap;
use std::sync::{Arc, Mutex};

#[derive(Clone, Default)]
pub struct TaskRegistry {
    tasks: Arc<Mutex<HashMap<String, usize>>>,
}

impl TaskRegistry {
    pub fn register(&self, id: impl Into<String>) -> usize {
        let id = id.into();
        let mut tasks = self.tasks.lock().expect("task registry");
        let next = tasks.len() + 1;
        tasks.insert(id, next);
        next
    }
    pub fn contains(&self, id: &str) -> bool {
        self.tasks.lock().expect("task registry").contains_key(id)
    }
    pub fn unregister(&self, id: &str) {
        self.tasks.lock().expect("task registry").remove(id);
    }
}
