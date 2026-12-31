//! ultraf-database — native UltraF component.
#![forbid(unsafe_code)]

pub mod connection;
pub mod driver;
pub mod pool;
pub mod query;
pub mod transaction;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    use super::VERSION;

    #[test]
    fn version_is_available() {
        assert_eq!(VERSION, env!("CARGO_PKG_VERSION"));
    }
}
