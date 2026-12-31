pub fn redact(value: &str) -> String {
    if value.is_empty() {
        value.into()
    } else {
        "[REDACTED]".into()
    }
}
