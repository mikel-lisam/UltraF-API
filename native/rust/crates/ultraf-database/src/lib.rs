//! ultraf-database — native UltraF component.
#![forbid(unsafe_code)]

pub mod pool;
pub mod connection;
pub mod transaction;
pub mod query;
pub mod driver;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    #[test]
    fn version_is_available() {
        assert!(!VERSION.is_empty());
    }
}
