//! ultraf-http — native UltraF component.
#![forbid(unsafe_code)]

pub mod body;
pub mod connection;
pub mod headers;
pub mod protocol;
pub mod request;
pub mod response;
pub mod server;
pub mod sse;
pub mod streaming;
pub mod websocket;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    use super::VERSION;

    #[test]
    fn version_is_available() {
        assert_eq!(VERSION, env!("CARGO_PKG_VERSION"));
    }
}
