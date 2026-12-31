from ultraf.responses import JSONResponse


def test_status_semantics():
    assert JSONResponse(status_code=204).status_code == 204
    assert JSONResponse(status_code=503).status_code == 503
