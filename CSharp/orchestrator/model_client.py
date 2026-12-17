import json
from urllib.request import Request, urlopen


class ModelUnavailable(RuntimeError):
    pass


def classify_with_model(text, endpoint, model_name, api_key=None, opener=urlopen):
    if not endpoint or not model_name:
        raise ModelUnavailable("MODEL_ENDPOINT e MODEL_NAME são necessários.")

    body = {
        "model": model_name,
        "temperature": 0,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Classify one absolute Kubernetes request. Reply only scale "
                    "(replica count), quota (namespace CPU limit in cores), or unknown."
                ),
            },
            {"role": "user", "content": text},
        ],
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    try:
        request = Request(endpoint, data=json.dumps(body).encode(), headers=headers)
        with opener(request, timeout=12) as response:
            result = json.load(response)["choices"][0]["message"]["content"]
    except (OSError, ValueError, LookupError, TypeError, AttributeError) as exc:
        raise ModelUnavailable("O serviço de modelo não devolveu uma resposta válida.") from exc

    if not isinstance(result, str):
        raise ModelUnavailable("O serviço de modelo não devolveu uma intenção textual.")
    intent = result.strip().lower()
    return intent if intent in {"scale", "quota"} else "unknown"
