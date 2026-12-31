import sys


def test_supported_python():
    assert sys.version_info >= (3, 11)
