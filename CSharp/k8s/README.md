# Kubernetes deployment

## Minikube with Helm

For a complete Minikube deployment managed as one Helm release, follow
[`chart/README.md`](../chart/README.md). The chart installs the gateway, all
five API services, the orchestrator, MongoDB, and MongoDB's persistent volume
claim.

## Existing manifest workflow

The manifest workflow below is retained for Docker Desktop Kubernetes.

1. Abra Docker Desktop.
2. Em Settings, selecione Kubernetes.
3. Ative "Enable Kubernetes".
4. Aguarde o estado "Kubernetes is running".
5. Confirme:

```powershell
kubectl config use-context docker-desktop
kubectl get nodes
```

Build and publish all six images to a registry accessible by the cluster.

Create the `mongodb-secret` Secret in the `tunaengine` namespace before applying
the manifests. Do not commit real credentials.

Apply resources:

```powershell
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/
kubectl -n tunaengine get pods
```

The MongoDB StatefulSet creates a `PersistentVolumeClaim` through `volumeClaimTemplates`.
