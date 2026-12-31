//! ultraf-validation — native UltraF component.
#![forbid(unsafe_code)]

pub mod constraints;
pub mod errors;
pub mod nested;
pub mod schema;
pub mod strict_mode;
pub mod validator;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    use super::VERSION;

    #[test]
    fn version_is_available() {
        assert_eq!(VERSION, env!("CARGO_PKG_VERSION"));
    }
}
