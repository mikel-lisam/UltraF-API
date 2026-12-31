use std::collections::HashMap;

#[derive(Debug, Clone, Default)]
pub struct Schema {
    pub fields: HashMap<String, String>,
}

impl Schema {
    pub fn field(&mut self, name: impl Into<String>, kind: impl Into<String>) {
        self.fields.insert(name.into(), kind.into());
    }
    pub fn contains(&self, name: &str) -> bool {
        self.fields.contains_key(name)
    }
}
