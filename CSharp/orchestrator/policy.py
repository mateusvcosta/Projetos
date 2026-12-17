"""Local intent classification and validation shared by both language backends."""
import json
import math
import re
import unicodedata
from collections import Counter

# Small supervised corpus. Cosine similarity between token counts and class centroids.
EXAMPLES = {
    "scale": (
        "escala o serviço para réplicas", "ajusta o número de réplicas",
        "quero instâncias do serviço", "reduz para cópias", "põe réplicas",
        "aumenta as réplicas", "scale deployment to replicas",
    ),
    "quota": (
        "define a quota de cpu do namespace em cores", "limita o cpu do namespace",
        "ajusta o limite total de cpu", "quero um teto de núcleos para cpu",
        "set namespace cpu quota to cores",
        "garante limites estritos de cpu no namespace",
        "ensure strict cpu limits in namespace",
    ),
}
STOP = set("a o de do da as os para em um the to of".split())


def words(text):
    normalized = unicodedata.normalize("NFKD", text.casefold())
    return re.findall(r"[a-z]+", normalized.encode("ascii", "ignore").decode())


def vector(text):
    return Counter(w for w in words(text) if w not in STOP)


CENTROIDS = {label: vector(" ".join(samples)) for label, samples in EXAMPLES.items()}


def classify(text):
    query = vector(text)
    scores = {}
    for label, model in CENTROIDS.items():
        dot = sum(count * model[word] for word, count in query.items())
        norm = math.sqrt(sum(n*n for n in model.values()) * sum(n*n for n in query.values()))
        scores[label] = dot / norm if norm else 0
    first, second = sorted(scores, key=scores.get, reverse=True)
    if scores[first] < 0.15 or scores[first] - scores[second] < 0.08:
        raise ValueError("Intenção ambígua ou desconhecida.")
    return first


def plan(text, services, max_replicas, max_cpu, classifier=classify, default_cpu_quota=None):
    if not isinstance(text, str) or not 1 <= len(text) <= 400:
        raise ValueError("Indique um pedido entre 1 e 400 caracteres.")
    tokens = set(words(text))
    language = set(words(" ".join(sentence for examples in EXAMPLES.values() for sentence in examples)))
    language.update(words("por favor coloca muda altera configura fixar estou a pedir manter o deployment do serviço com para os as no na em de da do the of please set run replicas cores replica instância cópia núcleo"))
    if tokens - language - services:
        raise ValueError("Pedido fora do vocabulário de escala ou quota deste namespace.")
    action = classifier(text)
    numbers = re.findall(r"(?<![\w.,+\-])\d+(?![\w.,]|\d)", text.rstrip("."))
    all_numbers = re.findall(r"\d+", text)
    if not all_numbers and action == "quota" and default_cpu_quota is not None:
        value = default_cpu_quota
    else:
        if len(numbers) != 1 or len(all_numbers) != 1:
            raise ValueError("Indique um único valor inteiro positivo.")
        value = int(numbers[0])
    targets = tokens.intersection(services)
    if action == "scale" and len(targets) == 1 and not tokens & {"cpu", "quota", "namespace", "cores", "nucleos"}:
        if 1 <= value <= max_replicas:
            return {"action": action, "service": targets.pop(), "value": value}
    if action == "quota" and "cpu" in tokens and not targets and not tokens & {"millicores", "replicas"}:
        if 1 <= value <= max_cpu:
            return {"action": action, "value": value}
    raise ValueError("Alvo, unidade ou valor fora da política deste namespace.")


def kubectl_args(result, release, namespace):
    if result["action"] == "scale":
        return [
            "kubectl",
            "scale",
            f"deployment/{release}-{result['service']}",
            f"--replicas={result['value']}",
            "--namespace",
            namespace,
        ]
    if result["action"] == "quota":
        patch = json.dumps(
            {"spec": {"hard": {"limits.cpu": str(result["value"])}}},
            separators=(",", ":"),
        )
        return [
            "kubectl",
            "patch",
            "resourcequota",
            f"{release}-budget",
            "--namespace",
            namespace,
            "--type=merge",
            "--patch",
            patch,
        ]
    raise ValueError("Ação Kubernetes não suportada.")
