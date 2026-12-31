"""Tests for the optional native extension and its Python fallback."""
import importlib
import importlib.util

import ultraf


def test_optional_native_import_is_safe():
    spec = importlib.util.find_spec("ultraf._native")
    if spec is None:
        # The pure-Python package remains importable without a compiled extension.
        assert ultraf.__version__
        assert ultraf.Application is not None
    else:
        native = importlib.import_module("ultraf._native")
        assert callable(native.available)
        assert callable(native.request_handle)


def test_bridge_module_imports():
    from ultraf.server import run, run_sync

    assert callable(run)
    assert callable(run_sync)
