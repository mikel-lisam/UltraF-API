use crate::json::JsonValue;

pub fn encode(value: &JsonValue) -> String {
    value.encode()
}
