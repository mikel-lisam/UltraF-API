use crate::json::JsonValue;

pub fn decode_null() -> JsonValue {
    JsonValue::Null
}
pub fn decode_string(value: &str) -> JsonValue {
    JsonValue::String(value.to_string())
}
