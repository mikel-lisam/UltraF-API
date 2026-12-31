use crate::{
    resource_limits::ResourceLimits, shutdown::Shutdown, task_registry::TaskRegistry,
    workers::Workers,
};

pub struct Runtime {
    pub workers: Workers,
    pub limits: ResourceLimits,
    pub tasks: TaskRegistry,
    pub shutdown: Shutdown,
}

impl Runtime {
    pub fn new(workers: usize) -> Self {
        Self {
            workers: Workers::new(workers),
            limits: ResourceLimits::default(),
            tasks: TaskRegistry::default(),
            shutdown: Shutdown::default(),
        }
    }
    pub fn request_shutdown(&self) {
        self.shutdown.request();
    }
    pub fn is_shutdown(&self) -> bool {
        self.shutdown.is_requested()
    }
}
