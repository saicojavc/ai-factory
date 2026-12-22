"""Transcribe una imagen con un modelo de visión de OpenRouter.

Uso:
    python3 ocr.py <imagen> [modelo]

Requiere OPENROUTER_API_KEY en el entorno (se carga de ~/.hermes/.env).
Si no se pasa modelo, usa el primero gratuito con visión de la lista; si el
catálogo cambia, el script lo elige solo en vez de fallar con un 404.
"""
import base64
import json
import os
import sys
import urllib.request

API = "https://openrouter.ai/api/v1/chat/completions"
MODELS = "https://openrouter.ai/api/v1/models"

PROMPT = (
    "Transcribe literalmente TODO el texto de esta captura, respetando el orden y la numeración. "
    "Conserva nombres de apps, botones, etiquetas y listas tal cual. No resumas."
)


def modelos_con_vision():
    req = urllib.request.Request(MODELS, headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"]})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)["data"]
    out = []
    for m in data:
        mods = (m.get("architecture") or {}).get("input_modalities") or []
        if m["id"].endswith(":free") and "image" in mods:
            out.append(m["id"])
    return out


def transcribe(path, model):
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": PROMPT},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
        ]}],
        "max_tokens": 2000,
    }
    req = urllib.request.Request(
        API,
        data=json.dumps(payload).encode(),
        headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"], "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)["choices"][0]["message"]["content"]


def main():
    if len(sys.argv) < 2:
        sys.exit("uso: ocr.py <imagen> [modelo]")
    if "OPENROUTER_API_KEY" not in os.environ:
        sys.exit("falta OPENROUTER_API_KEY: set -a; . ~/.hermes/.env; set +a")
    img = sys.argv[1]
    candidatos = [sys.argv[2]] if len(sys.argv) > 2 else modelos_con_vision()
    errores = []
    for m in candidatos[:4]:
        try:
            out = transcribe(img, m)
            if out and out.strip():
                print(out)
                return
            errores.append(f"{m}: respuesta vacía")
        except Exception as e:  # noqa: BLE001 - se prueban varios modelos a propósito
            errores.append(f"{m}: {e}")
    sys.exit("ningún modelo sirvió:\n  " + "\n  ".join(errores))


if __name__ == "__main__":
    main()
