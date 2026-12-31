# Deployment

Deployment configurations are provided for Docker, Kubernetes, Render, Fly.io, Cloud Run, and systemd.

- Build the image with `deployments/docker/Dockerfile`.
- Configure health checks at `/health`, `/health/ready`, and `/health/live`.
- Supply database and signing secrets through your platform's secret manager.
- Run the Go worker separately when background jobs are required.
