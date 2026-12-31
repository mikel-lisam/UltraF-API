#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ExecutionResult {
    pub status: u16,
    pub body: String,
    pub error: Option<String>,
}

impl ExecutionResult {
    pub fn success(status: u16, body: impl Into<String>) -> Self {
        Self {
            status,
            body: body.into(),
            error: None,
        }
    }
    pub fn failure(error: impl Into<String>) -> Self {
        Self {
            status: 500,
            body: String::new(),
            error: Some(error.into()),
        }
    }
}
