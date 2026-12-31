use std::collections::HashMap;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Route {
    pub path: String,
    pub methods: Vec<String>,
    pub name: String,
}

impl Route {
    pub fn new(path: impl Into<String>, method: impl Into<String>) -> Self {
        Self {
            path: path.into(),
            methods: vec![method.into().to_ascii_uppercase()],
            name: String::new(),
        }
    }
    pub fn matches(&self, method: &str, path: &str) -> Option<HashMap<String, String>> {
        if !self
            .methods
            .iter()
            .any(|item| item == &method.to_ascii_uppercase())
        {
            return None;
        }
        let expected: Vec<&str> = self.path.trim_matches('/').split('/').collect();
        let actual: Vec<&str> = path.trim_matches('/').split('/').collect();
        if expected.len() != actual.len() {
            return None;
        }
        let mut params = HashMap::new();
        for (pattern, value) in expected.into_iter().zip(actual) {
            if let Some(name) = pattern
                .strip_prefix('{')
                .and_then(|item| item.strip_suffix('}'))
            {
                let name = name.split(':').next().unwrap_or(name);
                params.insert(name.to_string(), value.to_string());
            } else if pattern != value {
                return None;
            }
        }
        Some(params)
    }
}
