from ultraf import Application

app = Application(title="Hello World")

@app.get("/")
def index():
    return {"message": "Hello from UltraF!"}

@app.get("/hello/{name}")
def hello(name: str):
    return {"message": f"Hello, {name}!"}

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app)
