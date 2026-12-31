//! ultraf-core — native UltraF component.
#![forbid(unsafe_code)]

pub mod application;
pub mod context;
pub mod error;
pub mod lifecycle;
pub mod metadata;
pub mod state;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    #[test]
    fn version_is_available() {
        assert!(!VERSION.is_empty());
    }
}
