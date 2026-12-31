"""Database driver registry."""
from .engine import Engine

DRIVERS = {"sqlite": Engine}

def get_driver(name: str):
    if name not in DRIVERS:
        raise ValueError(f"Unsupported database driver: {name}")
    return DRIVERS[name]

def register_driver(name: str, driver) -> None:
    DRIVERS[name] = driver
