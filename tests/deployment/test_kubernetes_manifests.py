from pathlib import Path


def test_kubernetes_resources():
    root = Path(__file__).parents[2] / "deployments/kubernetes"
    for name in ("deployment.yaml", "service.yaml", "network-policy.yaml", "horizontal-pod-autoscaler.yaml"):
        text = (root / name).read_text()
        assert "apiVersion:" in text and "kind:" in text
