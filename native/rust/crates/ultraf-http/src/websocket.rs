#[derive(Debug, Clone, PartialEq, Eq)]
pub enum WebSocketMessage {
    Text(String),
    Binary(Vec<u8>),
    Close,
}

#[derive(Debug, Default)]
pub struct WebSocket {
    pub messages: Vec<WebSocketMessage>,
}

impl WebSocket {
    pub fn send(&mut self, message: WebSocketMessage) {
        self.messages.push(message);
    }
    pub fn close(&mut self) {
        self.send(WebSocketMessage::Close);
    }
}
