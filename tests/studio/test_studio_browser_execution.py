import asyncio
from ultraf.studio.execution import BrowserExecutor, ExecutionPolicy

def test_browser_execution_disabled_by_default():
    result = asyncio.run(BrowserExecutor(ExecutionPolicy(browser_enabled=False)).execute({"url": "https://example.com"}))
    assert result.error == "Browser execution is disabled"
