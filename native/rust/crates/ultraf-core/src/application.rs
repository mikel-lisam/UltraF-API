use crate::{
    context::Context,
    error::Error,
    lifecycle::{Lifecycle, LifecycleState},
    state::State,
};

pub struct Application {
    pub name: String,
    pub version: String,
    pub state: State,
    lifecycle: Lifecycle,
}

impl Application {
    pub fn new(name: impl Into<String>, version: impl Into<String>) -> Self {
        Self {
            name: name.into(),
            version: version.into(),
            state: State::new(),
            lifecycle: Lifecycle::new(),
        }
    }
    pub fn start(&mut self) -> Result<(), Error> {
        self.lifecycle.transition(LifecycleState::Starting);
        self.lifecycle.transition(LifecycleState::Running);
        Ok(())
    }
    pub fn stop(&mut self) {
        self.lifecycle.transition(LifecycleState::Stopping);
        self.lifecycle.transition(LifecycleState::Stopped);
    }
    pub fn context(&self, request_id: &str) -> Context {
        Context::new(request_id)
    }
    pub fn is_running(&self) -> bool {
        self.lifecycle.state == LifecycleState::Running
    }
}
