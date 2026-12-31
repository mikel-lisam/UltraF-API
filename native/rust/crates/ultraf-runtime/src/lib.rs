//! ultraf-runtime — native UltraF component.
#![forbid(unsafe_code)]

pub mod executor;
pub mod resource_limits;
pub mod runtime;
pub mod scheduler;
pub mod shutdown;
pub mod supervision;
pub mod task_registry;
pub mod workers;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    use super::VERSION;

    #[test]
    fn version_is_available() {
        assert_eq!(VERSION, env!("CARGO_PKG_VERSION"));
    }
}
