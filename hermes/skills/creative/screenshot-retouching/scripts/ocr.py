"""Transcribe el texto de una captura con un modelo de visión por API.

Sirve para saber qué pantalla es una captura, leer un formulario o comprobar que el texto que se
acaba de redibujar es el correcto, sin depender del modelo de visión que tenga configurado el agente
(puede estar sin cupo o retirado del proveedor).

Uso:
    python3 ocr.py <imagen> [modelo]

La clave sale de ~/.hermes/.env (OPENROUTER_API_KEY). Si el modelo no responde, se prueba con los
otros gratis que aceptan imagen, consultando antes el catálogo.
"""
import base64
import json
import os
import sys
import urllib.request

API = "https://openrouter.ai/api/v1/chat/completions"
CATALOGO = "https://openrouter.ai/api/v1/models"
PROMPT = (
    "Transcribe literalmente TODO el texto de esta captura, respetando el orden y la numeración. "
    "Si hay nombres de apps, opciones o listas, consérvalos tal cual. No resumas."
)


def clave():
    k = os.environ.get("OPENROUTER_API_KEY")
    if k:
        return k
    with open(os.path.expanduser("~/.hermes/.env"), encoding="utf-8") as f:
        for linea in f:
            if linea.startswith("OPENROUTER_API_KEY="):
                return linea.split("=", 1)[1].strip().strip('"')
    sys.exit("falta OPENROUTER_API_KEY en ~/.hermes/.env")


def gratis_con_vision(token):
    req = urllib.request.Request(CATALOGO, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        datos = json.load(r)["data"]
    return [
        m["id"] for m in datos
        if m["id"].endswith(":free")
        and "image" in (m.get("architecture", {}).get("input_modalities") or [])
    ]


def transcribe(token, modelo, b64):
    cuerpo = {
        "model": modelo,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": PROMPT},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
            ],
        }],
        "max_tokens": 2000,
    }
    req = urllib.request.Request(
        API,
        data=json.dumps(cuerpo).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)["choices"][0]["message"]["content"]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ruta = sys.argv[1]
    token = clave()
    b64 = base64.b64encode(open(ruta, "rb").read()).decode()
    candidatos = ([sys.argv[2]] if len(sys.argv) > 2 else []) + gratis_con_vision(token)
    for modelo in dict.fromkeys(candidatos):
        try:
            print(transcribe(token, modelo, b64))
            return
        except Exception as e:  # modelo caído, sin cupo o sin visión: siguiente
            print(f"[ocr] {modelo}: {e}", file=sys.stderr)
    sys.exit("ningún modelo de visión respondió")


if __name__ == "__main__":
    main()
