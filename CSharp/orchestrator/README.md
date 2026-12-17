# Kubernetes orchestrator

The service accepts an instruction at `POST /operations`. Send a bearer token
and JSON containing the instruction. Requests are preview-only unless
`apply` is explicitly set to `true`:

```json
{
  "text": "Escala o serviço documents para 3 réplicas",
  "apply": false
}
```

The response contains the validated action and a `kubectl_command` argument
array showing the equivalent Kubernetes command. Pass the array directly to a
process runner; do not concatenate it into a shell command. With `apply: true`,
the orchestrator performs the corresponding patch using the official
Kubernetes Python client instead.

Supported actions are scaling a configured Deployment and changing the
namespace CPU `ResourceQuota`. A request to enforce strict CPU limits without
giving a number uses `orchestrator.quotaCpu` from the Helm values. Targets and
values are validated against the configured service allowlist and maximum
replica/CPU limits before either previewing or applying the operation.

For AI-backed intent classification, configure `orchestrator.modelEndpoint`
with an OpenAI Chat Completions-compatible URL and set `orchestrator.modelName`.
If the endpoint requires a key, create a Kubernetes Secret with an `apiKey`
entry and set `orchestrator.modelKeySecret` to its name. Without an endpoint,
the local classifier remains available. The model selects only the action;
the service independently parses and validates the target and values.
