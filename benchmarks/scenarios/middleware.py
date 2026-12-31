import asyncio

from ultraf import Application
from ultraf.middleware import RequestIDMiddleware
from ultraf.requests import Request

app = Application()
app.add_middleware(RequestIDMiddleware)

@app.get("/")
def index():
    return {"ok": True}

def run():
    return asyncio.run(app.handle(Request()))
