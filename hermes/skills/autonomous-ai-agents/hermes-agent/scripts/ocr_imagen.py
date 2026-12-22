#!/usr/bin/env python3
"""Transcribe una imagen con un modelo de visión gratis de OpenRouter.

Uso:  python3 ocr_imagen.py <ruta-imagen> ["pregunta"]

Por qué existe: el modelo de visión configurado en auxiliary.vision puede quedar
retirado por el proveedor (404 'no longer available'). En vez de fijar otro id a
mano —que caducará igual—, este script pregunta a /api/v1/models cuáles siguen
vivos, filtra los gratis con entrada de imagen y usa el primero que responda.

Lee OPENROUTER_API_KEY del entorno o de ~/.hermes/.env.
"""
import base64
import json
import os
import pathlib
import sys
import urllib.request

ENV = pathlib.Path.home() / ".hermes" / ".env"
PROMPT = (
    "Transcribe literalmente TODO el texto de esta imagen, respetando el orden, "
    "la numeración y los nombres propios. No resumas y no traduzcas."
)


def api_key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY")
    if key:
        return key
    for line in ENV.read_text().splitlines():
        if line.startswith("OPENROUTER_API_KEY="):
            return line.split("=", 1)[1].strip().strip("'\"")
    sys.exit("falta OPENROUTER_API_KEY")


def request(url, data=None, key=None):
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def vision_models(key):
    data = request("https://openrouter.ai/api/v1/models", key=key)["data"]
    return [
        m["id"]
        for m in data
        if m["id"].endswith(":free")
        and "image" in (m.get("architecture", {}).get("input_modalities") or [])
    ]


def transcribe(path, prompt, key):
    b64 = base64.b64encode(pathlib.Path(path).read_bytes()).decode()
    last = None
    for model in vision_models(key):
        payload = {
            "model": model,
            "messages": [{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url",
                     "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                ],
            }],
            # bajo: estos modelos razonan y con poco margen devuelven vacío
            "max_tokens": 2000,
        }
        try:
            out = request(
                "https://openrouter.ai/api/v1/chat/completions",
                data=json.dumps(payload).encode(),
                key=key,
            )
            return model, out["choices"][0]["message"]["content"]
        except Exception as exc:  # 429, 404, timeout: probar el siguiente
            last = f"{model}: {exc}"
    sys.exit(f"ningún modelo de visión respondió ({last})")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    prompt = sys.argv[2] if len(sys.argv) > 2 else PROMPT
    key = api_key()
    model, text = transcribe(path, prompt, key)
    print(f"# modelo: {model}", file=sys.stderr)
    print(text)


if __name__ == "__main__":
    main()
