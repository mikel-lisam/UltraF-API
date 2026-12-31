PYTHON ?= python3
.PHONY: install dev test lint format native rust-tests go-tests studio build

install:
	$(PYTHON) -m pip install -e '.[dev]'

dev:
	$(PYTHON) -m ultraf dev

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check python tests benchmarks tools
	$(PYTHON) -m mypy python/ultraf

format:
	$(PYTHON) -m ruff format python tests benchmarks tools

native:
	cargo build --workspace --release

rust-tests:
	cargo test --workspace

go-tests:
	cd services/ultraf-worker && go test ./...

studio:
	cd studio-ui && npm install && npm run dev

build:
	$(PYTHON) build/build_wheels.py
