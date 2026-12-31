use std::collections::HashMap;

pub fn parse_path(path: &str) -> HashMap<String, String> {
    let mut params = HashMap::new();
    for segment in path.trim_matches('/').split('/') {
        if let Some(name) = segment
            .strip_prefix('{')
            .and_then(|item| item.strip_suffix('}'))
        {
            params.insert(name.to_string(), String::new());
        }
    }
    params
}
