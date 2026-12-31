use crate::{content_types::ContentType, json::JsonValue};

pub fn encode_json_response(value: &JsonValue) -> (ContentType, String) {
    (ContentType::Json, value.encode())
}
