use crate::{body::Body, headers::Headers};

#[derive(Debug, Clone)]
pub struct Response {
    pub status: u16,
    pub headers: Headers,
    pub body: Body,
}

impl Response {
    pub fn new(status: u16) -> Self {
        Self {
            status,
            headers: Headers::new(),
            body: Body::default(),
        }
    }
    pub fn json(status: u16, body: impl Into<Body>) -> Self {
        let mut response = Self::new(status);
        response.headers.insert("content-type", "application/json");
        response.body = body.into();
        response
    }
    pub fn text(status: u16, body: impl Into<Body>) -> Self {
        let mut response = Self::new(status);
        response
            .headers
            .insert("content-type", "text/plain; charset=utf-8");
        response.body = body.into();
        response
    }
}

impl Default for Response {
    fn default() -> Self {
        Self::new(200)
    }
}
