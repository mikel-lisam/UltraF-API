"""`ultraf dev` auto-mounts Studio (development), `run` only on opt-in."""
import os

import ultraf.cli.diagnostics as diagnostics
import ultraf.server as server


def _capture(monkeypatch):
    captured = {}
    monkeypatch.setattr(server, "run_sync", lambda *args, **kwargs: captured.update(kwargs))
    monkeypatch.setattr(diagnostics, "load_app", lambda location: object())
    return captured


def test_dev_command_enables_development_studio(monkeypatch):
    _capture(monkeypatch)
    monkeypatch.delenv("ULTRAF_STUDIO", raising=False)
    from ultraf.cli.commands.dev import run

    run("main:app", "127.0.0.1", 8000, False)
    assert os.environ["ULTRAF_STUDIO"] == "development"


def test_dev_command_no_studio_disables(monkeypatch):
    _capture(monkeypatch)
    monkeypatch.delenv("ULTRAF_STUDIO", raising=False)
    from ultraf.cli.commands.dev import run

    run("main:app", "127.0.0.1", 8000, False, studio=False)
    assert os.environ["ULTRAF_STUDIO"] == "0"


def test_run_command_studio_opt_in(monkeypatch):
    _capture(monkeypatch)
    monkeypatch.delenv("ULTRAF_STUDIO", raising=False)
    from ultraf.cli.commands.run import run

    run("main:app", "127.0.0.1", 8000, 1)
    assert "ULTRAF_STUDIO" not in os.environ
    run("main:app", "127.0.0.1", 8000, 1, studio=True)
    assert os.environ["ULTRAF_STUDIO"] == "production"
