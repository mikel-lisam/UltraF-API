PYTHON ?= python3
.PHONY: install dev test lint format config-lint native rust-tests go-tests studio studio-build build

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

config-lint:
	taplo fmt --all -- --check
	typos .

native:
	cargo build --workspace --release

rust-tests:
	cargo test --workspace

go-tests:
	cd services/ultraf-worker && go test ./...

studio:
	cd studio-ui && npm ci && npm run dev

studio-build:
	$(PYTHON) tools/build_studio.py

build:
	$(PYTHON) build/build_wheels.py
