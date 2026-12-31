# Quickstart

Create an application and run it locally:

```python
from ultraf import Application

app = Application()

@app.get("/hello/{name}")
def hello(name: str):
    return {"message": f"Hello, {name}!"}
```

Save it as `main.py`, then run:

```bash
ultraf dev main:app
```

Open `http://127.0.0.1:8000/hello/UltraF`. The returned path parameter is converted to a string; use `{id:int}` for integer conversion.

Next, read [your first application](first-application.md) or [the routing guide](routing.md).
