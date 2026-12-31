# Dependency injection

Declare dependencies with `Depends`; nested dependencies are resolved recursively and cached per request.

```python
from ultraf.dependencies import Depends

async def current_user():
    return {"name": "Ada"}

@app.get("/me")
async def me(user=Depends(current_user)):
    return user
```

Override dependencies in tests with `DependencyOverrides` or provide a test double.
