# Docker

Build from the repository root:

```bash
docker build -f deployments/docker/Dockerfile -t ultraf-api .
docker run --rm -p 8000:8000 ultraf-api
```

Use `compose.yaml` for local development and `compose.production.yaml` for a multi-replica deployment. The image runs as a non-root user.
