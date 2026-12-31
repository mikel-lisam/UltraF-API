use std::collections::HashMap;
use ultraf_validation::{schema::Schema, validator::Validator};

#[test]
fn validator_checks_required_fields() {
    let mut schema = Schema::default();
    schema.field("name", "string");
    let validator = Validator::new(schema);
    assert!(validator.validate(&HashMap::new()).is_err());
    assert!(validator
        .validate(&HashMap::from([("name".into(), "Ada".into())]))
        .is_ok());
}
