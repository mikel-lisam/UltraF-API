from pathlib import Path


def test_platform_files():
    root = Path(__file__).parents[2]
    assert (root / "Cargo.toml").exists()
    assert (root / "services/ultraf-worker/go.mod").exists()
