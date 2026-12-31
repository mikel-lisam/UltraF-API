def test_native_package_metadata():
    from pathlib import Path
    assert (Path(__file__).parents[2] / "python/ultraf/_native.pyi").exists()

def test_server_runner_export():
    from ultraf.server import run, run_sync
    assert callable(run) and callable(run_sync)
