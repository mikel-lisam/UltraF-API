# Your first application

An UltraF application owns a router, middleware stack, state, and lifespan hooks.

```python
from ultraf import Application
from ultraf.responses import JSONResponse

app = Application(title="Example", debug=True)

@app.get("/")
def index():
    return {"message": "Hello"}

@app.post("/echo", methods=["POST"])
async def echo(request):
    return await request.json()

@app.get("/health")
def health():
    return JSONResponse({"status": "ok"})
```

Run it with `ultraf dev main:app`. Return dictionaries and lists for JSON responses, strings for text responses, or response objects for full control.
