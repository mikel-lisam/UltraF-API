import asyncio
import shutil

import pytest
from ultraf.studio.testing import JavaScriptRunner


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")
def test_javascript_runner():
    result = asyncio.run(JavaScriptRunner().run("if (1 + 1 !== 2) process.exit(1)"))
    assert result.passed
