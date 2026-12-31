# Cloud Run

Build and push the image from `deployments/docker/Dockerfile`, replace
`PROJECT` in `service.yaml`, and apply it with `gcloud run services replace`.
Store database and signing secrets in Cloud Secret Manager.
