//! ultraf-serialization — native UltraF component.
#![forbid(unsafe_code)]

pub mod json;
pub mod encoding;
pub mod decoding;
pub mod content_types;
pub mod response_encoder;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    #[test]
    fn version_is_available() {
        assert!(!VERSION.is_empty());
    }
}
