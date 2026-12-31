//! ultraf-security — native UltraF component.
#![forbid(unsafe_code)]

pub mod cors;
pub mod csrf;
pub mod headers;
pub mod origin;
pub mod rate_limit;
pub mod request_limits;
pub mod secret_redaction;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    use super::VERSION;

    #[test]
    fn version_is_available() {
        assert_eq!(VERSION, env!("CARGO_PKG_VERSION"));
    }
}
