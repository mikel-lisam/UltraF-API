//! ultraf-studio-bridge — native UltraF component.
#![forbid(unsafe_code)]

pub mod event_bridge;
pub mod execution_context;
pub mod request_executor;
pub mod result_adapter;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    use super::VERSION;

    #[test]
    fn version_is_available() {
        assert_eq!(VERSION, env!("CARGO_PKG_VERSION"));
    }
}
