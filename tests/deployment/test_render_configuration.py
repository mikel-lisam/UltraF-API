from pathlib import Path


def test_render_configuration():
    text = (Path(__file__).parents[2] / "deployments/render/render.yaml").read_text()
    assert "services:" in text and "healthCheckPath:" in text
