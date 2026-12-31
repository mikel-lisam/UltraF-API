# ULTRA-F API

<p align="center">
  <img src="docs/assets/ultra-f-api.png" alt="ULTRA-F API logo" width="480" />
</p>

**Maximum capability. Minimum complexity. Engineered without compromise.**

UltraF is a Python-first backend framework with a native Rust runtime architecture, a C ABI, a Go worker service, and the bundled ULTRA-F Studio API engineering platform.

Founded by **Edusei Mikel Lisamba** under **NURIØN DEV LABS**.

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
# Rust is required for Maturin package builds; Node 22 is required for Studio assets.
pip install -e '.[dev]'
python tools/build_studio.py
ultraf dev examples/hello-world/main.py
```

```python
from ultraf import Application, get

app = Application()

@app.get("/hello")
def hello():
    return {"message": "Hello from UltraF"}
```

Run the Python suite with `pytest`, the Rust workspace with `cargo test --workspace`, the Go worker with `go test ./...` from `services/ultraf-worker`, and Studio with `npm ci && npm run dev` from `studio-ui`. Native compilation and platform wheel checks require their respective toolchains; source-only Python use can set `PYTHONPATH=python` without compiling Rust.

See [the documentation](docs/index.md) for configuration, deployment, security, and Studio guides.
