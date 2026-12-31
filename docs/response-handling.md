# Response handling

Endpoints may return dictionaries, lists, strings, bytes, or response objects.

```python
from ultraf.responses import JSONResponse, RedirectResponse, StreamingResponse

@app.get("/old", methods=["GET"])
def old():
    return RedirectResponse("/new", status_code=301)
```

`JSONResponse`, `TextResponse`, `HTMLResponse`, `FileResponse`, `StreamingResponse`, and `SSEResponse` cover common response types.
