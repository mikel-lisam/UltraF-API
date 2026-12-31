#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ProtocolVersion {
    Http10,
    Http11,
    Http2,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Protocol {
    pub version: ProtocolVersion,
    pub keep_alive: bool,
}

impl Default for Protocol {
    fn default() -> Self {
        Self {
            version: ProtocolVersion::Http11,
            keep_alive: true,
        }
    }
}
