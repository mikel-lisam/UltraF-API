use crate::{connection::Connection, request::Request, response::Response};

pub struct Server {
    pub host: String,
    pub port: u16,
}

impl Server {
    pub fn new(host: impl Into<String>, port: u16) -> Self {
        Self {
            host: host.into(),
            port,
        }
    }
    pub fn handle(&self, request: Request) -> Response {
        let mut connection = Connection::new();
        connection.handle(request)
    }
    pub fn address(&self) -> String {
        format!("{}:{}", self.host, self.port)
    }
}
