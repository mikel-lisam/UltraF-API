use std::collections::HashMap;

#[derive(Debug, Clone, Default)]
pub struct ExecutionContext {
    pub request_id: Option<String>,
    pub variables: HashMap<String, String>,
}

impl ExecutionContext {
    pub fn new(request_id: impl Into<String>) -> Self {
        Self {
            request_id: Some(request_id.into()),
            ..Self::default()
        }
    }
}
