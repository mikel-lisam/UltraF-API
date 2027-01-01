"""Tests for multipart/form-data parsing and file upload injection."""
import asyncio

from ultraf import Application, UploadFile
from ultraf.requests import Request
from ultraf.testing import TestClient


def test_parse_urlencoded_form():
    from ultraf.requests.forms import parse_form

    fields = parse_form(b"name=alice&age=30")
    assert fields == {"name": "alice", "age": "30"}


def test_parse_multipart_text_and_files():
    from ultraf.requests.forms import parse_multipart

    boundary = "----UltraFTestBoundary"
    file_bytes = b"\x89PNG-fake-bytes"
    body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="username"\r\n\r\n'
        "alice\r\n"
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="avatar"; filename="a.png"\r\n'
        "Content-Type: image/png\r\n\r\n"
    ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

    content_type = f"multipart/form-data; boundary={boundary}"
    fields, files = parse_multipart(body, content_type)

    assert fields == {"username": "alice"}
    assert "avatar" in files
    assert files["avatar"].filename == "a.png"
    assert files["avatar"].content_type == "image/png"
    data = asyncio.run(files["avatar"].read())
    assert data == b"\x89PNG-fake-bytes"
    assert files["avatar"].size == len(b"\x89PNG-fake-bytes")


def test_multipart_missing_boundary_raises():
    from ultraf.requests.forms import MultipartParseError, parse_multipart

    try:
        parse_multipart(b"some body", "multipart/form-data")
        assert False, "Expected MultipartParseError"
    except MultipartParseError:
        pass


def test_request_files_returns_empty_for_non_multipart():
    request = Request("POST", body=b"{}", headers={"content-type": "application/json"})
    assert asyncio.run(request.files()) == {}


def test_request_form_multipart_returns_text_fields():
    boundary = "----UltraFTestBoundary"
    file_bytes = b"filedata"
    body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="username"\r\n\r\n'
        "alice\r\n"
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="avatar"; filename="a.png"\r\n\r\n'
    ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    request = Request(
        "POST",
        body=body,
        headers={"content-type": f"multipart/form-data; boundary={boundary}"},
    )
    fields = asyncio.run(request.form())
    assert fields == {"username": "alice"}


def test_upload_file_annotation_injects_parsed_file():
    app = Application()

    @app.post("/avatar")
    async def set_avatar(avatar: UploadFile):
        data = await avatar.read()
        return {"filename": avatar.filename, "size": len(data)}

    boundary = "----UltraFTestBoundary"
    body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="avatar"; filename="pic.jpg"\r\n'
        "Content-Type: image/jpeg\r\n\r\n"
    ).encode("utf-8") + b"JPEGDATA" + f"\r\n--{boundary}--\r\n".encode("utf-8")

    client = TestClient(app)
    try:
        response = client.post(
            "/avatar",
            content=body,
            headers={"content-type": f"multipart/form-data; boundary={boundary}"},
        )
        assert response.status_code == 200
        assert response.json() == {"filename": "pic.jpg", "size": 8}
    finally:
        client.close()


def test_upload_file_missing_returns_422():
    app = Application()

    @app.post("/avatar")
    async def set_avatar(avatar: UploadFile):
        return {"filename": avatar.filename}

    client = TestClient(app)
    try:
        response = client.post(
            "/avatar",
            content=b"{}",
            headers={"content-type": "application/json"},
        )
        assert response.status_code == 422
    finally:
        client.close()
