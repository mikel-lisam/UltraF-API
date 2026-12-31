"""Diagnose the local installation."""
def run() -> None:
    from ..diagnostics import doctor
    import json
    print(json.dumps(doctor(), indent=2))
