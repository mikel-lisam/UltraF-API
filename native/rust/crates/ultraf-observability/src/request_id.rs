use std::time::{SystemTime, UNIX_EPOCH};

pub fn request_id() -> String {
    let nanos = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_nanos();
    format!("req-{:x}", nanos)
}
