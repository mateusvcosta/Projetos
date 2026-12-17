# TunaEngine Helm chart

This is the canonical chart for local Minikube deployments. It installs the
gateway, all five API services, the Kubernetes orchestrator, MongoDB, and a
MongoDB `PersistentVolumeClaim` as one Helm release.

## Deploy to Minikube

Run these commands from the repository root:

```powershell
minikube start
.\scripts\build-minikube.ps1
helm install tunaengine .\chart --namespace tunaengine --create-namespace
```

The gateway uses a dynamically assigned NodePort by default; get its address
with `minikube service tunaengine-gateway --namespace tunaengine --url`. Set
`apis.gateway.service.nodePort` to reserve a specific port.
Alternatively, `.\deploy-k8s.ps1` builds all images and runs
`helm upgrade --install` with readiness waiting enabled.

The chart uses Minikube's default StorageClass for MongoDB. Configure its
persistent volume size with `mongo.storage`.

## Configuration

Override defaults in `values.yaml` or pass a values file to Helm. Configure
global or per-API replicas, service ports, environment variables, and
CPU/memory requests and limits. Image prefix, tag, and pull policy can be set
globally under `image`, or overridden per API with `apis.<name>.image`.
The gateway service type and NodePort are configurable under
`apis.gateway.service`. MongoDB storage and resource settings are under
`mongo`; orchestrator image, limits, model endpoint, and resources are under
`orchestrator`.

`deploy-k8s.ps1` assigns a unique local image tag on each run so rebuilt images
trigger a Kubernetes rollout. Direct chart deployments use the configured
`image.tag` value and must rebuild/re-tag images when changing application code.

The chart creates generated credentials in a Kubernetes Secret and retains
them during upgrades. The model API key is supplied through the Secret named
by `orchestrator.modelKeySecret`. Do not commit credentials or use disposable
local defaults in a shared cluster.
