//! ultraf-logging — native UltraF component.
#![forbid(unsafe_code)]

pub mod async_writer;
pub mod event;
pub mod filtering;
pub mod formatter;
pub mod python_bridge;
pub mod redaction;
pub mod rotation;
pub mod subscriber;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    use super::VERSION;

    #[test]
    fn version_is_available() {
        assert_eq!(VERSION, env!("CARGO_PKG_VERSION"));
    }
}
