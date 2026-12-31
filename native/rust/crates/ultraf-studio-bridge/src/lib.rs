//! ultraf-studio-bridge — native UltraF component.
#![forbid(unsafe_code)]

pub mod request_executor;
pub mod execution_context;
pub mod result_adapter;
pub mod event_bridge;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    #[test]
    fn version_is_available() {
        assert!(!VERSION.is_empty());
    }
}
