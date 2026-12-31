# Render

`deployments/render/render.yaml` defines web and worker services. Provide `DATABASE_URL`, `ULTRAF_QUEUE_URL`, and other secrets as encrypted environment variables.

The web service uses the Python start command and `/health` health check. The worker uses the Go worker image.
