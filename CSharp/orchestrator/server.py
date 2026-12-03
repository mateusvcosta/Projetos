import hmac
import json
import os
from urllib.request import Request, urlopen

from fastapi import Depends, FastAPI, Header, HTTPException
from kubernetes import client, config
from kubernetes.client.exceptions import ApiException
from pydantic import BaseModel, Field

from policy import classify, plan

app = FastAPI(title="TunaEngine • Orquestração")
namespace = os.environ["NAMESPACE"]
release = os.environ["RELEASE"]
services = set(os.environ["SERVICES"].split(","))
config.load_incluster_config()
apps = client.AppsV1Api()
core = client.CoreV1Api()


class Instruction(BaseModel):
    text: str = Field(min_length=1, max_length=400)
    apply: bool = False


def operator(authorization: str = Header(default="")):
    expected = "Bearer " + os.environ["OPERATOR_TOKEN"]
    if not hmac.compare_digest(authorization.encode(), expected.encode()):
        raise HTTPException(401, "Credencial de operador necessária.")


def intent(text):
    endpoint = os.getenv("MODEL_ENDPOINT")
    if not endpoint:
        return classify(text)
    body = {"model": os.environ["MODEL_NAME"], "temperature": 0,
            "messages": [{"role": "system", "content":
                          "Classify one absolute Kubernetes request. Reply only scale (replica count), quota (namespace CPU limit in cores), or unknown."},
                         {"role": "user", "content": text}]}
    headers = {"Content-Type": "application/json"}
    if os.getenv("MODEL_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["MODEL_KEY"]
    req = Request(endpoint, data=json.dumps(body).encode(), headers=headers)
    try:
        with urlopen(req, timeout=12) as response:
            return json.load(response)["choices"][0]["message"]["content"].strip().lower()
    except (OSError, ValueError, LookupError, TypeError, AttributeError) as exc:
        raise HTTPException(503, "Modelo indisponível.") from exc


@app.get("/health/live")
@app.get("/health/ready")
def health():
    return {"status": "ok"}


@app.post("/operations", dependencies=[Depends(operator)])
def operation(request: Instruction):
    try:
        result = plan(request.text, services, int(os.environ["MAX_REPLICAS"]),
                      int(os.environ["MAX_CPU"]), intent)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if request.apply:
        try:
            if result["action"] == "scale":
                apps.patch_namespaced_deployment_scale(
                    release + "-" + result["service"], namespace,
                    {"spec": {"replicas": result["value"]}}, _request_timeout=8)
            else:
                core.patch_namespaced_resource_quota(
                    release + "-budget", namespace,
                    {"spec": {"hard": {"limits.cpu": str(result["value"])}}}, _request_timeout=8)
        except ApiException as exc:
            raise HTTPException(502, f"Kubernetes recusou a operação ({exc.status}).") from exc
    return {"namespace": namespace, "applied": request.apply, **result}
