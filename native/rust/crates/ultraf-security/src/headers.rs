use std::collections::HashMap;

pub fn security_headers() -> HashMap<String, String> {
    HashMap::from([
        ("x-content-type-options".into(), "nosniff".into()),
        ("x-frame-options".into(), "DENY".into()),
        ("referrer-policy".into(), "no-referrer".into()),
    ])
}
