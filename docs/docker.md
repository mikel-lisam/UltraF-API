# Docker

Build from the repository root. The production Dockerfile compiles the native
extension in a pinned Rust stage and runs the resulting wheel as UID/GID 10001:

```bash
docker build -f deployments/docker/Dockerfile -t ultraf-api .
docker run --rm -p 8000:8000 \
  -v ultraf-data:/data \
  ultraf-api ultraf run main:app --host 0.0.0.0 --port 8000
```

Replace `main:app` with your application. The image exposes `/health/live` and
`/health/ready`; configure `/data` with a volume when using the default SQLite
URL. `deployments/docker/compose.yaml` is the development setup, while
`compose.production.yaml` deploys existing API and worker images with health
checks and restart policies.

The development image includes the Rust toolchain and editable install. The
worker image builds a static Go binary; the repository's Go-test and Docker
workflows validate it in CI. Run those workflows with Go and Docker available
before deploying a worker image.
