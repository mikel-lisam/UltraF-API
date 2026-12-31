"""Executor interface."""
from abc import ABC, abstractmethod

from .result import ExecutionResult


class BaseExecutor(ABC):
    @abstractmethod
    async def execute(self, request: dict, policy=None) -> ExecutionResult: ...

Executor = BaseExecutor
