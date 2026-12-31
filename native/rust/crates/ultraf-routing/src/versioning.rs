pub fn version_prefix(version: &str) -> String {
    format!("/v{}", version.trim_start_matches('v'))
}
