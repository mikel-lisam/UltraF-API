from ultraf.requests import Headers


def test_header_case_insensitivity():
    headers = Headers({"Content-Type": "application/json"})
    assert headers["content-type"] == "application/json"
    assert headers["CONTENT-TYPE"] == "application/json"
