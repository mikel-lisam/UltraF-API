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
    request = {"method": "GET", "path": "//health"}
    assert native.request_handle(request) == {"method": "GET", "path": "/health"}
    assert native.request_handle(request) is not request
    assert request["path"] == "//health"
    assert native.request_handle({"path": 42}) == {"path": "/42"}


def test_native_numeric_route_contract_matches_the_python_fallback():
    for value in ("+42", "１"):
        assert native.match_route("/values/{value:int}", f"/values/{value}") is None
        assert native.match_route("/values/{value:float}", f"/values/{value}") is None
    for value in ("NaN", "inf", "-inf"):
        assert native.match_route("/values/{value:float}", f"/values/{value}") is None
    for value in ("42", "-42"):
        assert native.match_route("/values/{value:int}", f"/values/{value}") == {
            "value": value
        }
    for value in ("1.0", ".5", "1.", "1e3", "1e+3", "-1.2E-3"):
        assert native.match_route("/values/{value:float}", f"/values/{value}") == {
            "value": value
        }
