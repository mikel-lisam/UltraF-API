#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ContentType {
    Json,
    Text,
    Html,
    Bytes,
}

impl ContentType {
    pub fn as_str(&self) -> &'static str {
        match self {
            Self::Json => "application/json",
            Self::Text => "text/plain",
            Self::Html => "text/html",
            Self::Bytes => "application/octet-stream",
        }
    }
}
