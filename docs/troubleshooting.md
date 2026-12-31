# Troubleshooting

## Module not found

Install the package with `pip install -e .` or set `PYTHONPATH=python` when running from a source checkout.

## Port already in use

Choose another port with `ultraf dev main:app --port 8001`.

## Studio cannot connect

Ensure the Python application is running and the Vite proxy target matches its host and port.

## Native build unavailable

The pure Python runtime does not require the native extension. Install Rust and run `cargo test --workspace` to build and test it.
