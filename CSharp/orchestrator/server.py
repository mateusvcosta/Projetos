import hmac
import json
import os
from urllib.request import Request, urlopen

from fastapi import Depends, FastAPI, Header, HTTPException
from kubernetes import client, config
from kubernetes.client.exceptions import ApiException
from pydantic import BaseModel, Field

from model_client import ModelUnavailable, classify_with_model
from policy import classify, kubectl_args, plan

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
    try:
        return classify_with_model(
            text,
            endpoint,
            os.getenv("MODEL_NAME", ""),
            os.getenv("MODEL_KEY"),
        )
    except ModelUnavailable as exc:
        raise HTTPException(503, "Modelo indisponível.") from exc


@app.get("/health/live")
@app.get("/health/ready")
def health():
    return {"status": "ok"}


@app.post("/operations", dependencies=[Depends(operator)])
def operation(request: Instruction):
    try:
        result = plan(request.text, services, int(os.environ["MAX_REPLICAS"]),
                      int(os.environ["MAX_CPU"]), intent,
                      default_cpu_quota=int(os.environ["DEFAULT_CPU_QUOTA"]))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    command = kubectl_args(result, release, namespace)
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
    return {
        "namespace": namespace,
        "applied": request.apply,
        "kubectl_command": command,
        **result,
    }
