"""OpenAPI generation uses the same route and model metadata as execution."""
from __future__ import annotations

from ultraf import Depends, Field, Model
from ultraf.openapi import OpenAPIGenerator
from ultraf.studio.api.explorer import routes


class ItemInput(Model):
    name: str = Field(min_length=2)


class ItemOutput(Model):
    id: int
    name: str


def dependency():
    return True


def test_openapi_contains_typed_operations_and_model_schemas():
    from ultraf import UltraF

    app = UltraF(title="Inventory", version="2.0.0", description="Inventory API")

    @app.post(
        "/items/{item_id:int}",
        tags=["items"],
        summary="Update an item",
        status_code=200,
    )
    async def update_item(
        item_id: int,
        item: ItemInput,
        verbose: bool = False,
        _=Depends(dependency),
    ) -> ItemOutput:
        return ItemOutput(id=item_id, name=item.name)

    document = OpenAPIGenerator(app).generate()
    operation = document["paths"]["/items/{item_id}"]["post"]
    assert operation["summary"] == "Update an item"
    assert operation["tags"] == ["items"]
    assert operation["parameters"][0]["schema"]["type"] == "integer"
    assert operation["requestBody"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ItemInput"
    }
    assert document["components"]["schemas"]["ItemInput"]["properties"]["name"]["min_length"] == 2
    assert operation["responses"]["200"]["content"]["application/json"]["schema"]["$ref"].endswith(
        "/ItemOutput"
    )
    assert app.openapi() == document
    assert routes(app)[0]["summary"] == "Update an item"


def test_openapi_schemas_are_json_serializable_with_validators():
    import json

    from ultraf import Field, Model, UltraF

    class Validated(Model):
        name: str = Field(min_length=1, validator=lambda value: len(value) < 10)

    app = UltraF()

    @app.post("/validated", request_model=Validated, response_model=Validated)
    def create(body: Validated):
        return Validated(name="x")

    document = app.openapi()
    # The validator callable must not leak into the document.
    assert "validator" not in document["components"]["schemas"]["Validated"]["properties"]["name"]
    json.dumps(document)  # must not raise
