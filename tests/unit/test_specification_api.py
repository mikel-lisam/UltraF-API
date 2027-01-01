"""Regression tests for the public API and HTTP semantics in specification 0.2."""
from ultraf import (
    HTTP,
    Depends,
    Field,
    Headers,
    Model,
    Response,
    UltraF,
)
from ultraf.testing import TestClient


class StudentCreate(Model):
    name: str = Field(min_length=2, max_length=100)
    age: int = Field(ge=16, le=100)
    email: str


def test_specification_public_aliases_and_application_metadata():
    app = UltraF(name="UniEd API", version="1.0.0", description="University API")
    assert app.name == "UniEd API"
    assert app.version == "1.0.0"
    assert app.description == "University API"
    assert issubclass(Model, object)


def test_typed_path_model_validation_and_automatic_post_status():
    app = UltraF()

    @app.get("/students/{student_id}")
    async def get_student(student_id: int):
        return {"id": student_id}

    @app.post("/students", status_code=201)
    async def create_student(student: StudentCreate):
        return {"student": student}

    client = TestClient(app)
    assert client.get("/students/42").json() == {"id": 42}
    assert client.get("/students/not-an-int").status_code == 404
    created = client.post(
        "/students", json={"name": "Mikel", "age": 21, "email": "m@example.com"}
    )
    assert created.status_code == 201
    assert created.json()["student"]["name"] == "Mikel"
    invalid = client.post("/students", json={"name": "M", "age": 10, "email": "x"})
    assert invalid.status_code == 422
    assert invalid.json()["detail"]


def test_json_collection_body_is_injected_without_a_special_parameter_name():
    app = UltraF()

    @app.post("/items", status_code=201)
    async def create_items(items: list[StudentCreate]):
        return {"count": len(items), "names": [item.name for item in items]}

    response = TestClient(app).post(
        "/items", json=[{"name": "Mikel", "age": 21, "email": "m@example.com"}]
    )
    assert response.status_code == 201
    assert response.json() == {"count": 1, "names": ["Mikel"]}


def test_explicit_status_and_response_data_take_precedence():
    app = UltraF()

    @app.post("/login", status_code=200)
    async def login():
        return {"message": "Authenticated"}

    @app.post("/explicit")
    async def explicit():
        return Response(data={"id": 101}, status_code=201)

    client = TestClient(app)
    assert client.post("/login").status_code == 200
    response = client.post("/explicit")
    assert response.status_code == 201
    assert response.json() == {"id": 101}
    assert response.headers["content-type"] == "application/json"


def test_empty_delete_head_and_automatic_options_semantics():
    app = UltraF()

    @app.get("/items/{item_id}")
    async def get_item(item_id: int):
        return {"id": item_id}

    @app.delete("/items/{item_id}")
    async def delete_item(item_id: int):
        return None

    client = TestClient(app)
    assert client.delete("/items/1").status_code == 204
    assert client.delete("/items/1").body == b""
    head = client.head("/items/1")
    assert head.status_code == 200
    assert head.body == b""
    assert head.headers["content-length"] == str(len(b'{"id": 1}'))
    options = client.options("/items/1")
    assert options.status_code == 204
    assert "GET" in options.headers["allow"]
    assert "HEAD" in options.headers["allow"]


def test_query_header_and_dependency_override_resolution():
    app = UltraF()

    async def current_value():
        return "original"

    @app.get("/params")
    async def params(q: int, headers: Headers, value=Depends(current_value)):
        return {"q": q, "header": headers.get("x-test"), "value": value}

    app.override_dependency(current_value, lambda: "override")
    response = TestClient(app).get("/params?q=4", headers={"x-test": "yes"})
    assert response.status_code == 200
    assert response.json() == {"q": 4, "header": "yes", "value": "override"}


def test_middleware_decorator_and_http_exception_namespace():
    app = UltraF()

    @app.middleware
    async def add_marker(request, next):
        response = await next(request)
        response.headers["x-marker"] = "present"
        return response

    @app.get("/missing")
    async def missing():
        raise HTTP.NotFound("Student not found")

    response = TestClient(app).get("/missing")
    assert response.status_code == 404
    assert response.json() == {"detail": "Student not found"}
    assert response.headers["x-marker"] == "present"


def test_repeated_query_values_are_available_to_typed_list_parameters():
    from ultraf.requests import QueryParams

    query = QueryParams("tag=one&tag=two&empty=")
    assert query["tag"] == "two"
    assert query.get_list("tag") == ["one", "two"]
    assert query.get_list("empty") == [""]
    app = UltraF()

    @app.get("/tags")
    async def tags(tag: list[str]):
        return {"tags": tag}

    assert TestClient(app).get("/tags?tag=one&tag=two").json() == {"tags": ["one", "two"]}


def test_missing_typed_input_is_a_validation_error_not_a_request_fallback():
    app = UltraF()

    @app.get("/required")
    async def required(value: int):
        return {"value": value}

    response = TestClient(app).get("/required")
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["value"]


def test_response_headers_are_case_insensitive_and_keep_repeated_values():
    from ultraf import Headers, Response

    headers = Headers([("X-Test", "one"), ("x-test", "two")])
    assert headers["X-TEST"] == "two"
    assert headers.get_list("x-test") == ["one", "two"]
    response = Response("ok", headers={"X-Request-ID": "abc"})
    assert response.headers["x-request-id"] == "abc"
    response.headers["X-Request-ID"] = "def"
    assert response.headers["x-request-id"] == "def"


def test_router_dependencies_execute_before_the_endpoint():
    from ultraf.routing import APIRouter

    calls = []

    def authorize():
        calls.append("dependency")

    router = APIRouter(dependencies=[Depends(authorize)])

    @router.get("/items")
    async def items():
        calls.append("endpoint")
        return []

    app = UltraF()
    app.include_router(router, prefix="/api")
    assert TestClient(app).get("/api/items").status_code == 200
    assert calls == ["dependency", "endpoint"]


def test_route_metadata_is_available_to_studio():
    app = UltraF()

    @app.get("/items", tags=["items"], summary="List items")
    async def list_items():
        return []

    route = app.routes[0]
    assert route.to_dict()["tags"] == ["items"]
    assert route.to_dict()["summary"] == "List items"
    assert route.to_dict()["methods"] == ["GET"]
