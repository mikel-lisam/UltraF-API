#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ServerSentEvent {
    pub event: Option<String>,
    pub data: String,
    pub id: Option<String>,
}

impl ServerSentEvent {
    pub fn encode(&self) -> String {
        let mut output = String::new();
        if let Some(event) = &self.event {
            output.push_str(&format!("event: {}\n", event));
        }
        if let Some(id) = &self.id {
            output.push_str(&format!("id: {}\n", id));
        }
        output.push_str(&format!("data: {}\n\n", self.data));
        output
    }
}
