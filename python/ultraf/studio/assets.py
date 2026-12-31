"""Static Studio asset serving."""
import mimetypes
from ultraf.responses import Response
from .manifest import asset_path

def get_asset(name: str) -> Response:
    try:
        path = asset_path(name)
    except (ValueError, OSError) as exc:
        from ultraf.exceptions import HTTPException

        raise HTTPException(404, "Asset not found") from exc
    if not path.is_file():
        from ultraf.exceptions import HTTPException
        raise HTTPException(404, "Asset not found")
    return Response(path.read_bytes(), media_type=mimetypes.guess_type(path.name)[0] or "application/octet-stream")
