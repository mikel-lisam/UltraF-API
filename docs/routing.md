# Routing

Routes map an HTTP method and path to an endpoint. Path parameters use `{name}` or a converter such as `{id:int}`.

```python
from ultraf.routing import APIRouter

router = APIRouter(prefix="/api")

@router.get("/users/{user_id:int}")
def get_user(user_id: int):
    return {"id": user_id}
```

Include a router with `app.include_router(router)`. Routes can be named and reversed with `router.url_path_for("route_name", id=42)`.
