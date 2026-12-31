"""Python test runner for trusted, explicitly supplied callables."""
import inspect

from .runners import TestRunner, TestRunResult


class PythonRunner(TestRunner):
    async def run_callable(self, function, *args, **kwargs) -> TestRunResult:
        try:
            result = function(*args, **kwargs)
            if inspect.isawaitable(result):
                result = await result
            return TestRunResult(getattr(function, "__name__", "python_test"), bool(result), error=None if result else "Test returned false")
        except Exception as exc:
            return TestRunResult(getattr(function, "__name__", "python_test"), False, error=str(exc))

PythonTestRunner = PythonRunner
