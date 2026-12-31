from pathlib import Path


def test_dockerfiles_exist():
    root = Path(__file__).parents[2]
    for name in ("Dockerfile", "Dockerfile.dev", "Dockerfile.worker"):
        assert (root / "deployments/docker" / name).exists()
