"""Studio asset manifest helpers."""
import json
from pathlib import Path

ASSETS_DIR = Path(__file__).parent / "assets"

def load_manifest() -> dict:
    path = ASSETS_DIR / "manifest.json"
    return json.loads(path.read_text()) if path.exists() else {"name": "ultraf-studio", "version": "0.1.1"}

def asset_path(name: str) -> Path:
    path = (ASSETS_DIR / name).resolve()
    if ASSETS_DIR.resolve() not in path.parents and path != ASSETS_DIR.resolve():
        raise ValueError("Invalid asset path")
    return path
