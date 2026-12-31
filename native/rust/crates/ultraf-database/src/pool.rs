use crate::connection::Connection;
use std::sync::{Arc, Mutex};

#[derive(Clone)]
pub struct Pool {
    connections: Arc<Mutex<Vec<Connection>>>,
}

impl Pool {
    pub fn new(size: usize, database: &str) -> Self {
        let connections = (0..size).map(|_| Connection::open(database)).collect();
        Self {
            connections: Arc::new(Mutex::new(connections)),
        }
    }
    pub fn len(&self) -> usize {
        self.connections.lock().expect("pool").len()
    }
    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }
}
