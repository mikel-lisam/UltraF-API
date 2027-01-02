"""Static Studio asset serving with a staged production-UI override."""
import mimetypes
from pathlib import Path

from ultraf.responses import Response

from .manifest import ASSETS_DIR


def _within(base: Path, name: str) -> Path:
    path = (base / name).resolve()
    root = base.resolve()
    if root not in path.parents and path != root:
        raise ValueError("Invalid asset path")
    return path


def asset_path(name: str) -> Path:
    # The staged directory contains the Vite production build.  Fall back to
    # the small source asset set for editable/source-only installations.
    staged = _within(ASSETS_DIR / "ui", name)
    if staged.is_file():
        return staged
    return _within(ASSETS_DIR, name)


def _index_path() -> Path:
    return asset_path("index.html")


def get_asset(name: str) -> Response:
    try:
        path = asset_path(name)
    except (ValueError, OSError) as exc:
        from ultraf.exceptions import HTTPException

        raise HTTPException(404, "Asset not found") from exc
    if not path.is_file():
        # SPA fallback: extensionless paths under /studio are client-side
        # routes (e.g. /studio/explorer), so serve the app shell instead of
        # a JSON 404.  Paths that look like files still 404 honestly.
        if Path(name).suffix:
            from ultraf.exceptions import HTTPException

            raise HTTPException(404, "Asset not found")
        fallback: Path | None
        try:
            fallback = _index_path()
        except (ValueError, OSError):
            fallback = None
        if fallback is None or not fallback.is_file():
            from ultraf.exceptions import HTTPException

            raise HTTPException(404, "Asset not found")
        path = fallback
    return Response(path.read_bytes(), media_type=mimetypes.guess_type(path.name)[0] or "application/octet-stream")


__all__ = ["asset_path", "get_asset"]
