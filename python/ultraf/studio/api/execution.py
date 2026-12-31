"""Execution API operations."""
from ..execution import ExecutionPolicy, NativeExecutor


async def execute_request(executor: NativeExecutor, request: dict, policy: ExecutionPolicy | None = None):
    return await executor.execute(request, policy)
