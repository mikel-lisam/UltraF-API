//! ultraf-routing — native UltraF component.
#![forbid(unsafe_code)]

pub mod conflict_detection;
pub mod matcher;
pub mod path_parameters;
pub mod route;
pub mod route_groups;
pub mod route_names;
pub mod route_table;
pub mod router;
pub mod versioning;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

#[cfg(test)]
mod tests {
    use super::VERSION;

    #[test]
    fn version_is_available() {
        assert_eq!(VERSION, env!("CARGO_PKG_VERSION"));
    }
}
