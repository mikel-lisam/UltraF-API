from ultraf.responses import HTMLResponse


def test_html_response_content_type():
    response = HTMLResponse("<script>alert(1)</script>")
    assert response.headers["content-type"].startswith("text/html")
    # Applications must escape untrusted HTML; the response type itself does not sanitize.
    assert response.text == "<script>alert(1)</script>"
