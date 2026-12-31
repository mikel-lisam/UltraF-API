#[derive(Debug, Clone, PartialEq, Eq)]
pub struct StudioEvent {
    pub kind: String,
    pub payload: String,
}

pub fn forward(event: StudioEvent) -> String {
    format!("{}:{}", event.kind, event.payload)
}
