use std::collections::HashMap;

pub fn flatten(prefix: &str, values: &HashMap<String, String>) -> HashMap<String, String> {
    values
        .iter()
        .map(|(key, value)| (format!("{}.{}", prefix, key), value.clone()))
        .collect()
}
