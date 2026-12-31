#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum LifecycleState {
    Created,
    Starting,
    Running,
    Stopping,
    Stopped,
    Failed,
}

#[derive(Debug, Default)]
pub struct Lifecycle {
    pub state: LifecycleState,
}

impl Lifecycle {
    pub fn new() -> Self {
        Self {
            state: LifecycleState::Created,
        }
    }
    pub fn transition(&mut self, next: LifecycleState) {
        self.state = next;
    }
}

impl Default for LifecycleState {
    fn default() -> Self {
        Self::Created
    }
}
