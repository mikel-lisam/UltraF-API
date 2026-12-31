use crate::{protocol::Protocol, request::Request, response::Response};

#[derive(Debug)]
pub struct Connection {
    pub protocol: Protocol,
    pub closed: bool,
}

impl Connection {
    pub fn new() -> Self {
        Self {
            protocol: Protocol::default(),
            closed: false,
        }
    }
    pub fn handle(&mut self, _request: Request) -> Response {
        self.closed = !self.protocol.keep_alive;
        Response::text(200, "OK")
    }
    pub fn close(&mut self) {
        self.closed = true;
    }
}

impl Default for Connection {
    fn default() -> Self {
        Self::new()
    }
}
