"""Test report generation."""
from .runners import TestRunResult


def build_report(results: list[TestRunResult]) -> dict:
    passed = sum(result.passed for result in results)
    return {"total": len(results), "passed": passed, "failed": len(results) - passed,
            "success": passed == len(results), "tests": [{
                "name": result.name, "passed": result.passed, "error": result.error,
                "assertions": result.assertions,
                "response": result.response.to_dict() if result.response else None,
            } for result in results]}

class Report:
    def __init__(self, results: list[TestRunResult]) -> None:
        self.data = build_report(results)

    def to_dict(self) -> dict:
        return self.data

    def to_json(self, **kwargs) -> str:
        import json
        return json.dumps(self.data, **kwargs)
