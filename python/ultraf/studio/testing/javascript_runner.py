"""Optional Node.js test runner with a timeout."""
import asyncio
import shutil
import tempfile
from pathlib import Path
from .runners import TestRunResult

class JavaScriptRunner:
    def __init__(self, timeout: float = 10) -> None:
        self.timeout = timeout

    async def run(self, script: str) -> TestRunResult:
        if not shutil.which("node"):
            return TestRunResult("javascript_test", False, error="Node.js is not installed")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.cjs"
            path.write_text(script)
            process = await asyncio.create_subprocess_exec("node", str(path), stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
            try:
                stdout, stderr = await asyncio.wait_for(process.communicate(), self.timeout)
            except asyncio.TimeoutError:
                process.kill()
                await process.communicate()
                return TestRunResult("javascript_test", False, error="JavaScript test timed out")
            passed = process.returncode == 0
            return TestRunResult("javascript_test", passed, error=None if passed else stderr.decode(errors="replace"))

JavaScriptTestRunner = JavaScriptRunner
