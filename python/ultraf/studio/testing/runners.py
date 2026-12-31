"""Test runner orchestration."""
from dataclasses import dataclass

from ..execution import ExecutionResult
from .assertions import AssertionFailure, evaluate


@dataclass
class TestRunResult:
    name: str
    passed: bool
    response: ExecutionResult | None = None
    error: str | None = None
    assertions: int = 0

class TestRunner:
    def __init__(self, executor=None) -> None:
        self.executor = executor

    async def run(self, test) -> TestRunResult:
        if not isinstance(test, dict):
            test = test.to_dict()
        if self.executor is None:
            raise ValueError("An executor is required")
        response = await self.executor.execute(test["request"])
        assertions = test.get("assertions", [])
        try:
            for assertion in assertions:
                evaluate(assertion, response)
            return TestRunResult(test.get("name", "test"), response.ok, response, assertions=len(assertions))
        except AssertionFailure as exc:
            return TestRunResult(test.get("name", "test"), False, response, str(exc), len(assertions))

    async def run_many(self, tests) -> list[TestRunResult]:
        results = []
        for test in tests:
            results.append(await self.run(test))
        return results
