"""Exercise an isolated SCC Helm release using the current kubectl context."""
import argparse
import base64
import json
import re
import subprocess
import time
import uuid
from contextlib import contextmanager
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--namespace", required=True)
    parser.add_argument("--release", default="scc")
    parser.add_argument("--context", default="minikube")
    parser.add_argument("--replace-mongo", action="store_true",
                        help="Replace the MongoDB pod in this test release to verify its PVC")
    args = parser.parse_args()
    prefix = args.release + "-"
    base = ["kubectl", "--context", args.context, "-n", args.namespace]

    def kube(*argv):
        return subprocess.check_output(base + list(argv), text=True, timeout=220).strip()

    @contextmanager
    def forward(service):
        port = kube("get", "svc", prefix + service, "-o", "jsonpath={.spec.ports[0].port}")
        proc = subprocess.Popen(base + ["port-forward", "--address", "127.0.0.1",
                               "svc/" + prefix + service, ":" + port, "--pod-running-timeout=30s"],
                               stdout=subprocess.PIPE, text=True)
        try:
            line = proc.stdout.readline()
            match = re.search(r"127\.0\.0\.1:(\d+)", line)
            require(match, "Port-forward falhou para " + service)
            yield "http://127.0.0.1:" + match[1]
        finally:
            proc.terminate()
            proc.wait(timeout=10)

    def call(url, payload=None, token=None, status=200):
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = "Bearer " + token
        request = Request(url, headers=headers, data=json.dumps(payload).encode() if payload is not None else None)
        try:
            response = urlopen(request, timeout=12)
        except HTTPError as exc:
            response = exc
        with response:
            require(response.status == status, f"{url}: HTTP {response.status}, esperado {status}")
            return json.load(response)

    with forward("gateway") as gateway, forward("orchestrator") as operator:
        for route in ["members", "roles", "documents", "doc-types", "events", "inventory", "checklists"]:
            require(isinstance(call(gateway + "/api/" + route), list), "Resposta inválida em " + route)
        print("OK • Gateway e sete rotas dos cinco serviços", flush=True)
        inventory = gateway + "/api/inventory"
        label = "SCC-" + uuid.uuid4().hex
        item = call(inventory, {"designation": label, "brand": "SCC"}, status=201)
        url = inventory + "/" + item["id"]
        require(call(url)["designation"] == label, "Leitura inicial falhou")
        print("OK • criação e leitura", item["id"], flush=True)
        if args.replace_mongo:
            pod = prefix + "mongo-0"
            claim = "data-" + pod
            original_uid = kube("get", "pod", pod, "-o", "jsonpath={.metadata.uid}")
            volume = kube("get", "pvc", claim, "-o", "jsonpath={.spec.volumeName}")
            require(volume, "PVC sem volume")
            kube("delete", "pod", pod, "--wait=true", "--timeout=120s")
            kube("rollout", "status", "sts/" + prefix + "mongo", "--timeout=180s")
            require(kube("get", "pod", pod, "-o", "jsonpath={.metadata.uid}") != original_uid, "Pod não substituído")
            require(kube("get", "pvc", claim, "-o", "jsonpath={.spec.volumeName}") == volume, "Volume mudou")
            deadline = time.monotonic() + 90
            while True:
                try:
                    record = call(url)
                    break
                except (RuntimeError, URLError, TimeoutError):
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(2)
            require(record["id"] == item["id"] and record["designation"] == label, "Registo alterado")
            print("OK • mesmo artigo e volume após substituição do pod MongoDB", flush=True)

        token = base64.b64decode(kube("get", "secret", prefix + "credentials",
                                     "-o", "jsonpath={.data.operator}")).decode()
        endpoint = operator + "/operations"
        target = "deploy/" + prefix + "inventory"
        initial = int(kube("get", target, "-o", "jsonpath={.spec.replicas}"))
        desired = 2 if initial == 1 else 1
        instruction = {"text": f"Escala inventory para {desired} réplicas"}
        call(endpoint, instruction, status=401)
        call(endpoint, {"text": "Escala inventory para 999 réplicas", "apply": True}, token, 422)
        preview = call(endpoint, instruction, token)
        require(not preview["applied"] and preview["value"] == desired, "Pré-visualização inválida")
        require(preview["kubectl_command"][:3] == [
            "kubectl", "scale", "deployment/" + prefix + "inventory",
        ], "Comando de pré-visualização inválido")
        require(int(kube("get", target, "-o", "jsonpath={.spec.replicas}")) == initial, "Alteração inesperada")
        try:
            call(endpoint, {**instruction, "apply": True}, token)
            kube("rollout", "status", target, "--timeout=120s")
            require(int(kube("get", target, "-o", "jsonpath={.status.readyReplicas}")) == desired, "Escala falhou")
        finally:
            kube("scale", target, "--replicas=" + str(initial))
        quota = "quota/" + prefix + "budget"
        old = json.loads(kube("get", quota, "-o", "json"))["spec"]["hard"]["limits.cpu"]
        strict_preview = call(
            endpoint,
            {"text": "Garante limites estritos de CPU no namespace"},
            token,
        )
        require(
            strict_preview["action"] == "quota" and strict_preview["value"] == int(old),
            "A quota predefinida não foi usada na instrução de CPU",
        )
        try:
            call(endpoint, {"text": "Define a quota de CPU do namespace em 6 cores", "apply": True}, token)
            require(json.loads(kube("get", quota, "-o", "json"))["spec"]["hard"]["limits.cpu"] == "6", "Quota falhou")
        finally:
            kube("patch", quota, "--type=merge", "-p", json.dumps({"spec": {"hard": {"limits.cpu": old}}}))
        print("OK • autenticação, recusa, pré-visualização, escala e quota observadas no Kubernetes", flush=True)


if __name__ == "__main__":
    main()
