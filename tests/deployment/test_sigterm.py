from pathlib import Path


def test_systemd_restart_policy():
    text = (Path(__file__).parents[2] / "deployments/systemd/ultraf.service").read_text()
    assert "Restart=on-failure" in text
