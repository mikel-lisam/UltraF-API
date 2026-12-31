use crate::shutdown::Shutdown;

pub struct Supervisor {
    pub shutdown: Shutdown,
    pub restart_delay_seconds: u64,
}

impl Supervisor {
    pub fn new() -> Self {
        Self {
            shutdown: Shutdown::default(),
            restart_delay_seconds: 1,
        }
    }
    pub fn should_restart(&self) -> bool {
        !self.shutdown.is_requested()
    }
}

impl Default for Supervisor {
    fn default() -> Self {
        Self::new()
    }
}
