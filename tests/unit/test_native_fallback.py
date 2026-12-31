"""The native boundary has identical source-checkout fallback behavior."""
from ultraf import native


def test_native_boundary_is_optional_and_reports_its_mode():
    assert native.available() is native.native_available
    assert native.version()
    assert native.runtime_info()["implementation"] in {"python", "rust"}


def test_native_path_primitives_match_the_python_contract():
    assert native.normalize_path("//users///42") == "/users/42"
    assert native.match_route("/users/{id:int}", "/users/42") == {"id": "42"}
    assert native.match_route("/users/{id:int}", "/users/not-an-int") is None
    assert native.match_route("/users/{name}", "/users/Mikel") == {"name": "Mikel"}


def test_native_request_handoff_preserves_the_request_mapping():
    request = {"method": "GET", "path": "/health"}
    assert native.request_handle(request) == request
    assert native.request_handle(request) is not request
