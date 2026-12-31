# UltraF-API

UltraF is a typed Python web framework with an optional native Rust runtime, a C ABI, a Go worker service, and a React-based Studio for API exploration and testing.

## Repository layout

- `python/ultraf` — Python framework and Studio backend
- `native/rust` — native Rust workspace
- `native/c` — C ABI and tests
- `services/ultraf-worker` — Go background worker
- `studio-ui` — Studio web application
- `tests` — unit, integration, security, deployment, and conformance tests
- `deployments` — Docker, Kubernetes, and platform configuration
- `docs` — user guide, API reference, architecture, and guides

## Quick start

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
ultraf dev examples/hello-world/main.py
```

```python
from ultraf import Application, get

app = Application()

@app.get("/hello")
def hello():
    return {"message": "Hello from UltraF"}
```

Run the test suite with `pytest`, the Rust workspace with `cargo test --workspace`, the Go worker with `go test ./...` from `services/ultraf-worker`, and Studio with `npm install && npm run dev` from `studio-ui`.

See [the documentation](docs/index.md) for configuration, deployment, security, and Studio guides.
