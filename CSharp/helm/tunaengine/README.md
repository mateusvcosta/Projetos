# TunaEngine Helm chart

The chart installs the gateway, all five API services, and MongoDB (including
its persistent volume claim) in one Helm release. The gateway is exposed on
NodePort `30080` by default, so it can be reached from Minikube.

## Deploy to Minikube

Start Minikube and build the service images in its container runtime:

```powershell
minikube start
minikube image build -t tunaengine-gateway:local -f TunaEngine.Gateway\Dockerfile TunaEngine.Gateway
minikube image build -t tunaengine-members-service:local -f TunaEngine.MembersService\Dockerfile TunaEngine.MembersService
minikube image build -t tunaengine-events-service:local -f TunaEngine.EventsService\Dockerfile TunaEngine.EventsService
minikube image build -t tunaengine-documents-service:local -f TunaEngine.DocumentsService\Dockerfile TunaEngine.DocumentsService
minikube image build -t tunaengine-inventory-service:local -f TunaEngine.InventoryService\Dockerfile TunaEngine.InventoryService
minikube image build -t tunaengine-checklists-service:local -f TunaEngine.ChecklistsService\dockerfile TunaEngine.ChecklistsService
helm install tunaengine .\helm\tunaengine --namespace tunaengine --create-namespace
```

Run the commands from the repository root. The final command creates the
namespace if needed and installs all chart resources. Open the application with
`minikube service tunaengine-gateway-service --namespace tunaengine`
or use `minikube service ... --url` to print its URL.

The chart uses the default Minikube StorageClass for MongoDB's persistent
volume claim. Set `mongodb.persistence.storageClass` if the cluster uses a
different class.

## Configuration

Override any values with a values file or `--set`. Each entry under
`services` supports `replicas`, `image.repository`, `image.tag`,
`image.pullPolicy`, `port`, `service.port`, `resources.requests`,
`resources.limits`, and additional `env` values. The gateway service also
supports `service.type` and `service.nodePort`. MongoDB image, resources,
credentials, connection string, and persistent volume size are configurable
under `mongodb`. Set `ingress.enabled=true` and configure `ingress.className`
and `ingress.host` to create an Ingress instead of relying only on NodePort.

For local development, the chart defaults MongoDB to `tunaengine` /
`local-dev-password`. Do not use these defaults outside a disposable local
cluster. For a pre-created Kubernetes Secret, set
`mongodb.auth.existingSecret` and provide keys `MONGO_INITDB_ROOT_USERNAME`,
`MONGO_INITDB_ROOT_PASSWORD`, and `MongoDb__ConnectionString`. Otherwise,
override `mongodb.auth.username` and `mongodb.auth.password`; set
`mongodb.connectionString` if the credentials need URI encoding.
