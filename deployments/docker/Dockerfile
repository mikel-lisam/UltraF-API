# syntax=docker/dockerfile:1
FROM rust:1.82-slim AS rust-toolchain

FROM python:3.12-slim AS build
COPY --from=rust-toolchain /usr/local/cargo /usr/local/cargo
COPY --from=rust-toolchain /usr/local/rustup /usr/local/rustup
ENV CARGO_HOME=/usr/local/cargo \
    RUSTUP_HOME=/usr/local/rustup \
    PATH=/usr/local/cargo/bin:$PATH \
    PIP_NO_CACHE_DIR=1
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir 'maturin>=1.7,<2.0'
WORKDIR /src
COPY pyproject.toml README.md LICENSE MANIFEST.in Cargo.toml Cargo.lock ./
COPY python ./python
COPY native ./native
RUN maturin build --release --out /wheels --interpreter python

FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    ULTRAF_HOST=0.0.0.0 \
    ULTRAF_PORT=8000 \
    ULTRAF_DATABASE_URL=sqlite:////data/ultraf.db
RUN groupadd --gid 10001 ultraf \
    && useradd --uid 10001 --gid 10001 --no-create-home ultraf \
    && mkdir -p /data \
    && chown 10001:10001 /data
WORKDIR /app
COPY --from=build /wheels /wheels
RUN pip install --no-cache-dir /wheels/*.whl \
    && rm -rf /wheels
COPY configs ./configs
COPY deployments/docker/entrypoint.sh /usr/local/bin/ultraf-entrypoint
RUN chmod 0555 /usr/local/bin/ultraf-entrypoint

EXPOSE 8000
USER 10001:10001
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live', timeout=3)" || exit 1
ENTRYPOINT ["ultraf-entrypoint"]
CMD ["ultraf", "run", "main:app", "--host", "0.0.0.0", "--port", "8000"]
