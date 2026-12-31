//! ultraf-runtime — native UltraF component.
#![forbid(unsafe_code)]

pub mod runtime;
pub mod executor;
pub mod workers;
pub mod scheduler;
pub mod shutdown;
pub mod supervision;
pub mod task_registry;
pub mod resource_limits;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    #[test]
    fn version_is_available() {
        assert!(!VERSION.is_empty());
    }
}
