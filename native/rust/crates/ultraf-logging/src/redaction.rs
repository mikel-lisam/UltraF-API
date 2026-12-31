use std::collections::HashMap;

pub fn redact(fields: &mut HashMap<String, String>) {
    for (key, value) in fields.iter_mut() {
        if key.to_ascii_lowercase().contains("secret")
            || key.to_ascii_lowercase().contains("token")
            || key.to_ascii_lowercase().contains("password")
        {
            *value = "[REDACTED]".into();
        }
    }
}
