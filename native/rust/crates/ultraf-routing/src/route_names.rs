use std::collections::HashSet;

pub fn unique_name(existing: &HashSet<String>, name: &str) -> String {
    if !existing.contains(name) {
        return name.to_string();
    }
    let mut index = 2;
    loop {
        let candidate = format!("{}_{}", name, index);
        if !existing.contains(&candidate) {
            return candidate;
        }
        index += 1;
    }
}
