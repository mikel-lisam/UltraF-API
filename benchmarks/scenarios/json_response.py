from ultraf.responses import JSONResponse


def run():
    return JSONResponse({"message": "hello", "count": 1})
