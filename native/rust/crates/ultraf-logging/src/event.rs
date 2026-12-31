use std::collections::HashMap;

#[derive(Debug, Clone)]
pub struct Event {
    pub level: String,
    pub message: String,
    pub fields: HashMap<String, String>,
}

impl Event {
    pub fn info(message: impl Into<String>) -> Self {
        Self {
            level: "INFO".into(),
            message: message.into(),
            fields: HashMap::new(),
        }
    }
}
