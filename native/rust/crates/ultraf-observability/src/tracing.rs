#[derive(Debug, Clone)]
pub struct Span {
    pub trace_id: String,
    pub name: String,
}

impl Span {
    pub fn new(name: impl Into<String>, trace_id: impl Into<String>) -> Self {
        Self {
            trace_id: trace_id.into(),
            name: name.into(),
        }
    }
}
