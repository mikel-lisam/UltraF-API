from ultraf.responses import JSONResponse, RedirectResponse, SSEResponse, TextResponse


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


def test_negotiate_prefers_json_when_preferred():
    from ultraf.responses import JSONResponse
    from ultraf.responses.negotiation import negotiate

    response = negotiate("application/json;q=1, text/html;q=0.5", {"x": 1})
    assert isinstance(response, JSONResponse)


def test_negotiate_html_is_escaped():
    from ultraf.responses.negotiation import negotiate

    response = negotiate("text/html", {"x": "<script>alert(1)</script>"})
    assert "<script>" not in response.body.decode()
    assert "&lt;script&gt;" in response.body.decode()


def test_sse_response_does_not_set_connection_header():
    response = SSEResponse("hello")
    assert "connection" not in response.headers
