#[derive(Debug, Default)]
pub struct Connection {
    pub database: String,
    pub closed: bool,
}

impl Connection {
    pub fn open(database: impl Into<String>) -> Self {
        Self {
            database: database.into(),
            closed: false,
        }
    }
    pub fn close(&mut self) {
        self.closed = true;
    }
    pub fn is_closed(&self) -> bool {
        self.closed
    }
}
