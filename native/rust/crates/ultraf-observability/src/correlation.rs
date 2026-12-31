pub fn correlation_id(trace_id: &str, request_id: &str) -> String {
    format!("{}:{}", trace_id, request_id)
}
