# Render

Copy `render.yaml` into a Render Blueprint and provide `DATABASE_URL` and
`ULTRAF_QUEUE_URL` as secret environment variables. The web service exposes
`/health`; the worker uses the container image built from
`deployments/docker/Dockerfile.worker`.
