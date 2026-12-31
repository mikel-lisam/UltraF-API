#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct ResourceLimits {
    pub max_tasks: usize,
    pub max_memory_bytes: usize,
    pub timeout_seconds: u64,
}

impl Default for ResourceLimits {
    fn default() -> Self {
        Self {
            max_tasks: 1024,
            max_memory_bytes: 512 * 1024 * 1024,
            timeout_seconds: 30,
        }
    }
}
