//! ultraf-security — native UltraF component.
#![forbid(unsafe_code)]

pub mod headers;
pub mod cors;
pub mod csrf;
pub mod rate_limit;
pub mod request_limits;
pub mod origin;
pub mod secret_redaction;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    #[test]
    fn version_is_available() {
        assert!(!VERSION.is_empty());
    }
}
