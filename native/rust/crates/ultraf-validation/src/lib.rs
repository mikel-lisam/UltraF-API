//! ultraf-validation — native UltraF component.
#![forbid(unsafe_code)]

pub mod schema;
pub mod constraints;
pub mod validator;
pub mod errors;
pub mod nested;
pub mod strict_mode;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    #[test]
    fn version_is_available() {
        assert!(!VERSION.is_empty());
    }
}
