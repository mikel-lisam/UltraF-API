"""Diagnose the local installation."""
def run() -> None:
    import json

    from ..diagnostics import doctor
    print(json.dumps(doctor(), indent=2))
