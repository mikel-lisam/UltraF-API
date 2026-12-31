# Kubernetes

The manifests in `deployments/kubernetes` include namespace, configuration, service, deployments, RBAC, ingress, network policy, disruption budget, and autoscaling resources.

Replace example hosts and secret values, then apply the kustomization:

```bash
kubectl apply -k deployments/kubernetes
```

Create real secrets with your cluster's secret management process rather than committing `secret.example.yaml` values.
