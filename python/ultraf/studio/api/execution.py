"""Execution API operations."""
from ..execution import NativeExecutor, ExecutionPolicy

async def execute_request(executor: NativeExecutor, request: dict, policy: ExecutionPolicy | None = None):
    return await executor.execute(request, policy)
