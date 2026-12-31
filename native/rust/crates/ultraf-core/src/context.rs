use crate::state::State;

#[derive(Clone, Default)]
pub struct Context {
    pub request_id: Option<String>,
    pub state: State,
}

impl Context {
    pub fn new(request_id: impl Into<String>) -> Self {
        Self {
            request_id: Some(request_id.into()),
            state: State::new(),
        }
    }
}
