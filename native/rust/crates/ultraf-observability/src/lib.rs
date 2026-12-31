//! ultraf-observability — native UltraF component.
#![forbid(unsafe_code)]

pub mod metrics;
pub mod tracing;
pub mod request_id;
pub mod correlation;
pub mod health;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    #[test]
    fn version_is_available() {
        assert!(!VERSION.is_empty());
    }
}
