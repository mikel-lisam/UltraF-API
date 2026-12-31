"""Simple prompt helpers."""
def prompt(message: str, default: str = "") -> str:
    value = input(f"{message} [{default}]: ").strip()
    return value or default

def confirm(message: str, default: bool = False) -> bool:
    value = input(f"{message} [{'Y/n' if default else 'y/N'}]: ").strip().lower()
    return value in {"y", "yes"} if value else default
