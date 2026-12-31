//! ultraf-serialization — native UltraF component.
#![forbid(unsafe_code)]

pub mod content_types;
pub mod decoding;
pub mod encoding;
pub mod json;
pub mod response_encoder;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    use super::VERSION;

    #[test]
    fn version_is_available() {
        assert_eq!(VERSION, env!("CARGO_PKG_VERSION"));
    }
}
