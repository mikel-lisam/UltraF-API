"""Static Studio asset serving."""
import mimetypes
from ultraf.responses import Response
from .manifest import asset_path

def get_asset(name: str) -> Response:
    path = asset_path(name)
    if not path.is_file():
        from ultraf.exceptions import HTTPException
        raise HTTPException(404, "Asset not found")
    return Response(path.read_bytes(), media_type=mimetypes.guess_type(path.name)[0] or "application/octet-stream")
