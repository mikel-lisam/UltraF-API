//! ultraf-http — native UltraF component.
#![forbid(unsafe_code)]

pub mod server;
pub mod connection;
pub mod request;
pub mod response;
pub mod headers;
pub mod body;
pub mod streaming;
pub mod websocket;
pub mod sse;
pub mod protocol;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    #[test]
    fn version_is_available() {
        assert!(!VERSION.is_empty());
    }
}
