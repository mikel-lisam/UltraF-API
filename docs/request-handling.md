# Request handling

The request object provides the method, URL, headers, query parameters, path parameters, cookies, and asynchronous body readers.

```python
@app.post("/users", methods=["POST"])
async def create_user(request):
    data = await request.json()
    return {"received": data}
```

Use `await request.body()` for raw bytes, `await request.text()` for text, and `await request.form()` for URL-encoded forms.
