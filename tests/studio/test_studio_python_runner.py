import asyncio

from ultraf.studio.testing import PythonRunner


def test_python_runner():
    result = asyncio.run(PythonRunner().run_callable(lambda: True))
    assert result.passed
