use crate::{execution_context::ExecutionContext, result_adapter::ExecutionResult};

pub struct RequestExecutor;

impl RequestExecutor {
    pub fn execute(_context: &ExecutionContext, request: &str) -> ExecutionResult {
        ExecutionResult::success(200, request)
    }
}
