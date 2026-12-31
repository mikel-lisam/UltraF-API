use crate::{errors::ValidationError, schema::Schema};

pub struct Validator {
    pub schema: Schema,
}

impl Validator {
    pub fn new(schema: Schema) -> Self {
        Self { schema }
    }
    pub fn validate(
        &self,
        values: &std::collections::HashMap<String, String>,
    ) -> Result<(), Vec<ValidationError>> {
        let mut errors = Vec::new();
        for field in self.schema.fields.keys() {
            if !values.contains_key(field) {
                errors.push(ValidationError::new(field.clone(), "required"));
            }
        }
        if errors.is_empty() {
            Ok(())
        } else {
            Err(errors)
        }
    }
}
