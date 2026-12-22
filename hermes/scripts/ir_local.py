#!/usr/bin/env python3
"""Redacta el borrador del radar de ingresos con el modelo LOCAL (Ollama).

El agente solo aporta la evidencia (búsquedas ya hechas, guardadas en JSON); la prosa la escribe
gemma4 en local. Sin evidencia no se inventa nada: si el JSON está vacío, el script falla.

  python3 ir_local.py                     # usa /tmp/ir_evidence.json
  python3 ir_local.py --evidence ruta.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import urllib.request

OLLAMA = "http://127.0.0.1:11434/api/chat"
MODEL = "gemma4:12b"
BASE = pathlib.Path.home() / ".hermes/income-radar"

SYSTEM = """Eres el redactor del radar semanal de ideas de negocio para Jorge, ingeniero de software
en Miami. Escribes en español, directo, sin hype, sin tablas. Tu única fuente es la evidencia que
te doy: no inventes enlaces, precios, fechas ni estudios. Si un dato no está en la evidencia, no lo
escribas.

Formato exacto de salida (texto plano):

RADAR DE INGRESOS — <fecha>

1. <nombre de la idea> — <puntuación>/10
Cuña: una frase.
Evidencia: 2-3 hallazgos con enlace, solo de la lista.
Quién paga: rol + rango de precio si aparece en la evidencia.
Ángulo Miami: lo que solo se ve desde Miami.
MVP en 2 semanas: lo mínimo que ya cobra.
Primer cliente: el canal concreto.
Riesgo real: por qué podría fracasar.

(repite para 2 y 3 como máximo)

DESCARTADO: 1-3 líneas con el motivo.

ACCIÓN DE LA SEMANA: una sola, medible, en 30 minutos.

Reglas: máximo 450 palabras. Si la evidencia solo sostiene una o dos ideas, entrega esas y escribe
"solo pasaron N, no relleno". Puntúa de 0 a 10 con estos cinco criterios, 2 puntos cada uno:
evidencia citable, comprador alcanzable, construible en semanas, defensa, primeros 1.000 $ en 90 días.
"""


def ensure_server() -> bool:
    """Levanta `ollama serve` si no está escuchando (un reinicio deja el cron sin modelo)."""
    import subprocess, time
    for _ in range(2):
        try:
            with urllib.request.urlopen("http://127.0.0.1:11434/api/version", timeout=3):
                return True
        except Exception:
            exe = pathlib.Path.home() / ".local/ollama/bin/ollama"
            if not exe.exists():
                return False
            subprocess.Popen([str(exe), "serve"], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True,
                             env={**__import__("os").environ, "OLLAMA_HOST": "127.0.0.1:11434"})
            time.sleep(6)
    return False


def load_evidence(path: pathlib.Path) -> list[dict]:
    data = json.loads(path.read_text())
    if isinstance(data, dict):
        data = data.get("results") or data.get("evidence") or []
    return data


def evidence_text(items: list[dict]) -> str:
    lines = []
    for i, it in enumerate(items, 1):
        angle = it.get("angle") or it.get("query") or ""
        title = (it.get("title") or it.get("t") or "").strip()
        url = it.get("url") or it.get("u") or ""
        snip = (it.get("snippet") or it.get("s") or "").strip()
        lines.append(f"[{i}] ángulo: {angle}\n    {title}\n    {url}\n    {snip[:280]}")
    return "\n".join(lines) if lines else "(sin evidencia)"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence", default="/tmp/ir_evidence.json")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--timeout", type=int, default=3600)
    a = ap.parse_args()

    path = pathlib.Path(a.evidence)
    if not path.exists():
        print(f"ERROR: no hay evidencia en {path}. El agente debe dejar ahí los hallazgos antes.")
        return 2
    ensure_server()
    items = load_evidence(path)
    if not items:
        print("ERROR: la evidencia está vacía; no se redacta un informe sin fuentes.")
        return 2

    today = dt.date.today().isoformat()
    seen_file = BASE / "ideas.jsonl"
    seen = []
    if seen_file.exists():
        for line in seen_file.read_text().splitlines():
            try:
                seen.append(json.loads(line).get("slug", ""))
            except ValueError:
                pass

    user = (f"Fecha de hoy: {today}.\n\n"
            f"Ideas ya publicadas (no las repitas): {', '.join(s for s in seen if s) or 'ninguna'}.\n\n"
            f"Evidencia recogida esta semana:\n\n{evidence_text(items)}")

    body = json.dumps({
        "model": a.model,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
        "stream": False,
        "options": {"temperature": 0.4, "num_ctx": 8192, "num_predict": 900},
    }).encode()

    req = urllib.request.Request(OLLAMA, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=a.timeout) as r:
            data = json.load(r)
    except Exception as exc:
        print(f"ERROR: el modelo local no respondió ({exc}). ¿Está `ollama serve` levantado?")
        return 2

    text = (data.get("message") or {}).get("content", "").strip()
    if not text:
        print("ERROR: el modelo local devolvió una respuesta vacía.")
        return 2

    (BASE / "reports").mkdir(parents=True, exist_ok=True)
    out = BASE / "reports" / f"{today}-local.md"
    out.write_text(text + "\n")
    ev = data.get("eval_count", 0)
    ev_d = (data.get("eval_duration") or 1) / 1e9
    print(text)
    print(f"\n_(borrador local: {a.model}, {ev} tokens a {ev / ev_d:.1f} tok/s · {out.name})_")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
