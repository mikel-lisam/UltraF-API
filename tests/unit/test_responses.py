from ultraf.responses import JSONResponse, TextResponse, RedirectResponse, SSEResponse

def test_json_response():
    response = JSONResponse({"ok": True}, status_code=201)
    assert response.status_code == 201
    assert response.json() == {"ok": True}
    assert response.headers["content-type"] == "application/json"

def test_text_and_redirect():
    assert TextResponse("hello").text == "hello"
    response = RedirectResponse("/next", status_code=302)
    assert response.headers["location"] == "/next"

def test_sse_response():
    response = SSEResponse({"message": "hello"})
    assert response.headers["content-type"].startswith("text/event-stream")
