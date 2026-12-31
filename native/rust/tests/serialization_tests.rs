use ultraf_serialization::json::JsonValue;

#[test]
fn json_values_encode() {
    let value = JsonValue::String("hello".into());
    assert_eq!(value.encode(), "\"hello\"");
}
