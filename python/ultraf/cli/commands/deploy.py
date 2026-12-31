"""Validate deployment configuration without performing an unsafe deploy."""
from __future__ import annotations

from pathlib import Path

_TARGETS = {
    "docker": "deployments/docker/compose.yaml",
    "kubernetes": "deployments/kubernetes/kustomization.yaml",
    "k8s": "deployments/kubernetes/kustomization.yaml",
    "render": "deployments/render/render.yaml",
    "fly": "deployments/fly/fly.toml",
    "cloud-run": "deployments/cloud-run/service.yaml",
    "systemd": "deployments/systemd/ultraf.service",
}


def run(target: str = "docker", config: str | None = None) -> None:
    """Check that a target configuration exists and is readable.

    Deployment requires platform credentials and an explicit operational
    decision, so this command intentionally does not push images or apply
    manifests.  Use the platform's deployment command after reviewing the
    selected file.
    """
    if target not in _TARGETS:
        raise ValueError(f"Unknown deployment target: {target}")
    if config:
        path = Path(config).expanduser()
    else:
        root = Path(__file__).resolve().parents[4]
        path = root / _TARGETS[target]
    if not path.is_file():
        raise FileNotFoundError(
            f"Deployment configuration not found: {path}. Pass --config with a valid file."
        )
    # Parsing is deliberately left to the target's validator (docker compose,
    # kubectl/kustomize, or the platform CLI); this command checks the input.
    with path.open("rb"):
        pass
    print(f"Deployment target: {target}")
    print(f"Configuration ready for review: {path}")


__all__ = ["run"]
