//! ultraf-logging — native UltraF component.
#![forbid(unsafe_code)]

pub mod event;
pub mod formatter;
pub mod subscriber;
pub mod async_writer;
pub mod filtering;
pub mod redaction;
pub mod rotation;
pub mod python_bridge;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    #[test]
    fn version_is_available() {
        assert!(!VERSION.is_empty());
    }
}
