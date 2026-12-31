//! ultraf-observability — native UltraF component.
#![forbid(unsafe_code)]

pub mod correlation;
pub mod health;
pub mod metrics;
pub mod request_id;
pub mod tracing;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    use super::VERSION;

    #[test]
    fn version_is_available() {
        assert_eq!(VERSION, env!("CARGO_PKG_VERSION"));
    }
}
