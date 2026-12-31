#[derive(Debug, Clone, Copy)]
pub struct RequestLimits {
    pub max_body_bytes: usize,
    pub max_header_bytes: usize,
}

impl RequestLimits {
    pub fn allows_body(&self, size: usize) -> bool {
        size <= self.max_body_bytes
    }
    pub fn allows_headers(&self, size: usize) -> bool {
        size <= self.max_header_bytes
    }
}
