# Kubernetes

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Deploy UltraF on Kubernetes for scalable, orchestrated production deployments. This guide covers
the provided manifests, how to apply them, and the key resources involved.

## Table of Contents

- [Kubernetes Overview](#kubernetes-overview)
- [Manifests](#manifests)
- [Applying the Manifests](#applying-the-manifests)
- [Configuration and Secrets](#configuration-and-secrets)
- [Health Probes](#health-probes)
- [Autoscaling](#autoscaling)
- [Networking](#networking)
- [Production Considerations](#production-considerations)

## Kubernetes Overview

The manifests in `deployments/kubernetes` provide a complete Kubernetes deployment for UltraF,
covering all the resources needed for a production deployment.

## Manifests

The `deployments/kubernetes` directory contains a kustomization with the following resources:

| Resource | Purpose |
| --- | --- |
| **Namespace** | Isolates the UltraF deployment |
| **ConfigMap** | Non-secret configuration values |
| **Service** | Exposes the API within the cluster |
| **Deployments** | The API and worker deployments |
| **RBAC** | Role and role bindings for the service account |
| **Ingress** | Routes external traffic to the service |
| **Network Policy** | Restricts network access |
| **Disruption Budget** | Ensures availability during rollouts |
| **HPA** | Horizontal pod autoscaler |

## Applying the Manifests

Apply the entire kustomization with a single command:

```bash
kubectl apply -k deployments/kubernetes
```

This applies all resources in the correct order. To view what will be applied first:

```bash
kubectl apply -k deployments/kubernetes --dry-run=server
```

## Configuration and Secrets

### Configuration

Non-secret configuration is provided via a ConfigMap. Override values as needed for your
environment.

### Secrets

The manifests include a `secret.example.yaml` as a template. **Never commit real secrets.**
Create real secrets with your cluster's secret management process:

```bash
# Create secrets via your platform's tooling
kubectl create secret generic ultraf-secrets \
  --from-literal=ULTRAF_SECRET_KEY="your-real-secret" \
  --from-literal=ULTRAF_DATABASE_URL="postgresql://user:pass@db:5432/app"
```

Or use a secret manager (Sealed Secrets, External Secrets Operator, Vault) to manage secrets
securely.

## Health Probes

The deployments configure Kubernetes probes against UltraF's health endpoints:

| Probe | Endpoint | Purpose |
| --- | --- | --- |
| **Liveness** | `/health/live` | Restart the container if the process is unresponsive |
| **Readiness** | `/health/ready` | Remove the container from service rotation if dependencies aren't ready |
| **Startup** | `/health/startup` | Wait for the app to finish initializing before running liveness/readiness |

```yaml
livenessProbe:
  httpGet:
    path: /health/live
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10

readinessProbe:
  httpGet:
    path: /health/ready
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 5

startupProbe:
  httpGet:
    path: /health/startup
    port: 8000
  failureThreshold: 30
  periodSeconds: 10
```

See [Health Checks](health-checks.md) for the health system and [Deployment](deployment.md#health-checks)
for production health configuration.

## Autoscaling

The HPA (Horizontal Pod Autoscaler) automatically scales the API deployment based on CPU or memory
utilization:

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
spec:
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```

### Scaling the worker

The worker deployment can be scaled independently based on queue depth (if using a message broker
that supports it):

```bash
kubectl scale deployment ultraf-worker --replicas=3
```

## Networking

### Ingress

The Ingress resource routes external traffic to the API service. Configure the host and TLS
certificate for your domain:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
spec:
  rules:
    - host: api.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: ultraf-api
                port:
                  number: 8000
```

### Network Policy

The Network Policy restricts which pods can communicate with the API, limiting exposure to only
what's necessary:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
spec:
  podSelector:
    matchLabels:
      app: ultraf-api
  ingress:
    - from:
        - podSelector: {}  # Only pods in the namespace
      ports:
        - port: 8000
```

## Production Considerations

### Resource requests and limits

Set resource requests and limits to ensure stable scheduling and prevent resource starvation:

```yaml
resources:
  requests:
    memory: "256Mi"
    cpu: "250m"
  limits:
    memory: "512Mi"
    cpu: "1"
```

### Rolling updates

The deployment uses rolling updates by default. Configure the strategy for controlled rollouts:

```yaml
strategy:
  type: RollingUpdate
  rollingUpdate:
    maxSurge: 1
    maxUnavailable: 0
```

### Persistent volumes

If using SQLite (not recommended for production), provision a PersistentVolumeClaim. For production,
use an external database (PostgreSQL/MySQL) and configure `ULTRAF_DATABASE_URL`.

### Graceful shutdown

Kubernetes sends a SIGTERM on pod termination. UltraF's graceful shutdown handles this — it stops
accepting new requests, drains in-flight work, and runs shutdown hooks. Ensure the
`terminationGracePeriodSeconds` is sufficient:

```yaml
spec:
  terminationGracePeriodSeconds: 30
```

See [Deployment](deployment.md#graceful-shutdown) for graceful shutdown details.

## Summary

- The `deployments/kubernetes` manifests provide a complete K8s deployment
- Apply with `kubectl apply -k deployments/kubernetes`
- Create real secrets with your cluster's secret management — never commit secrets
- Health probes use `/health/live`, `/health/ready`, and `/health/startup`
- The HPA scales the API automatically; scale the worker independently
- The Ingress routes external traffic; the Network Policy restricts access
- Set resource requests/limits, configure rolling updates, and use an external database

See [Deployment](deployment.md) for the full production guide, [Docker](docker.md) for container
deployment, and [Health Checks](health-checks.md) for health endpoint details.
