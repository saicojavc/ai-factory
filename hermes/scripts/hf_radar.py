#!/usr/bin/env python3
"""radar — qué se mueve hoy en Hugging Face.

Recolecta de la API pública (sin clave): modelos en tendencia, modelos recién publicados,
datasets, demos (Spaces) y papers del día. Filtra por lo que le sirve a Jorge (voz, imagen,
vídeo, modelos pequeños que corren en local, Android) y escribe:

  data/<fecha>/facts.json   datos crudos, para que nadie invente cifras
  data/<fecha>/digest.md    informe legible, determinista
  data/seen.json            ids ya vistos, para no repetir todos los días

Uso:  python3 radar.py [--date YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import urllib.parse
import urllib.request

DATA = pathlib.Path(os.environ.get("HF_RADAR_DATA",
                                        pathlib.Path.home() / ".hermes/hf-radar/data"))
API = "https://huggingface.co/api"
UA = {"User-Agent": "hf-radar/1.0 (personal digest)"}

# etiquetas que le interesan: lo que puede usar para sus vídeos o para Android
TOPICS = {
    "voz": ("text-to-speech", "automatic-speech-recognition", "audio", "speech"),
    "imagen/vídeo": ("text-to-image", "image-to-video", "text-to-video", "image-text-to-text",
                     "diffusers", "video"),
    "texto": ("text-generation", "text2text-generation", "conversational"),
    "código": ("code", "coding"),
}


def get(path: str, **params) -> list | dict:
    url = f"{API}/{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.load(r)


def topic_of(item: dict) -> str:
    tags = " ".join(str(t).lower() for t in (item.get("tags") or []))
    tag = str(item.get("pipeline_tag") or "").lower()
    for name, keys in TOPICS.items():
        if any(k in tag or k in tags for k in keys):
            return name
    return "otros"


def params_b(item: dict) -> float | None:
    """Tamaño en miles de millones de parámetros, si el nombre o los tags lo dicen."""
    for t in (item.get("tags") or []):
        s = str(t).lower()
        if s.endswith("b") and s[:-1].replace(".", "").isdigit():
            try:
                return float(s[:-1])
            except ValueError:
                pass
    for tok in str(item.get("id", "")).replace("-", " ").split():
        s = tok.lower().rstrip("b")
        if tok.lower().endswith("b") and s.replace(".", "").isdigit():
            try:
                return float(s)
            except ValueError:
                pass
    return None


def load_seen() -> set[str]:
    p = DATA / "seen.json"
    if p.exists():
        try:
            return set(json.loads(p.read_text()))
        except Exception:  # noqa: BLE001
            return set()
    return set()


def save_seen(seen: set[str]) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    # solo los últimos 4000 ids: el fichero no debe crecer sin freno
    (DATA / "seen.json").write_text(json.dumps(sorted(seen)[-4000:]))


def collect(day: str) -> dict:
    facts: dict = {"date": day, "models": [], "new_models": [], "datasets": [],
                   "spaces": [], "papers": [], "errors": []}

    try:
        raw = get("models", sort="trendingScore", direction=-1, limit=40,
                  full="false", config="false")
        for m in raw:
            facts["models"].append({
                "id": m.get("id"), "likes": m.get("likes"), "downloads": m.get("downloads"),
                "task": m.get("pipeline_tag"), "topic": topic_of(m),
                "params_b": params_b(m), "created": (m.get("createdAt") or "")[:10],
                "url": f"https://huggingface.co/{m.get('id')}",
            })
    except Exception as e:  # noqa: BLE001
        facts["errors"].append(f"modelos: {e}")

    # "nuevos con tracción": salen de la propia lista de tendencia (ordenar por fecha trae
    # repos de prueba con 0 likes). Un modelo de la última semana con likes ya es noticia.
    cutoff = (dt.date.fromisoformat(day) - dt.timedelta(days=7)).isoformat()
    facts["new_models"] = [m for m in facts["models"]
                           if (m.get("created") or "") >= cutoff and (m.get("likes") or 0) >= 20]

    try:
        for d in get("datasets", sort="trendingScore", direction=-1, limit=15):
            facts["datasets"].append({"id": d.get("id"), "likes": d.get("likes"),
                                      "url": f"https://huggingface.co/datasets/{d.get('id')}"})
    except Exception as e:  # noqa: BLE001
        facts["errors"].append(f"datasets: {e}")

    try:
        for s in get("spaces", sort="trendingScore", direction=-1, limit=15):
            facts["spaces"].append({"id": s.get("id"), "likes": s.get("likes"),
                                    "url": f"https://huggingface.co/spaces/{s.get('id')}"})
    except Exception as e:  # noqa: BLE001
        facts["errors"].append(f"spaces: {e}")

    try:
        daily = get("daily_papers", date=day) or []
        if not daily:                      # fin de semana o día sin curaduría
            daily = [{"paper": x, "upvotes": x.get("upvotes") or 0}
                     for x in get("papers", limit=12)]
        for p in daily[:12]:
            paper = p.get("paper") or {}
            facts["papers"].append({"title": paper.get("title"), "upvotes": p.get("upvotes"),
                                    "id": paper.get("id"),
                                    "url": f"https://huggingface.co/papers/{paper.get('id')}"})
    except Exception as e:  # noqa: BLE001
        facts["errors"].append(f"papers: {e}")

    return facts


def digest(facts: dict, seen: set[str]) -> str:
    out = [f"# Hugging Face · {facts['date']}", ""]

    fresh = [m for m in facts["models"] if m["id"] not in seen]
    top = fresh[:8] or facts["models"][:8]
    if top:
        out.append("## En tendencia")
        for m in top:
            size = f" · {m['params_b']:g}B" if m.get("params_b") else ""
            out.append(f"- **{m['id']}** — {m.get('task') or 'sin tarea'}{size} · "
                       f"❤ {m.get('likes')} · ⤓ {m.get('downloads')}\n  {m['url']}")
        out.append("")

    nuevos = [m for m in facts["new_models"] if m["id"] not in seen][:6]
    if nuevos:
        out.append("## Recién publicados (últimos 3 días con tracción)")
        for m in nuevos:
            size = f" · {m['params_b']:g}B" if m.get("params_b") else ""
            out.append(f"- **{m['id']}** — {m.get('task') or 'sin tarea'}{size} · "
                       f"❤ {m.get('likes')} · desde {m['created']}\n  {m['url']}")
        out.append("")

    small = [m for m in facts["models"]
             if m.get("params_b") and m["params_b"] <= 9 and m["topic"] != "otros"][:5]
    if small:
        out.append("## Corren en local (≤9B)")
        for m in small:
            out.append(f"- **{m['id']}** — {m['params_b']:g}B · "
                       f"{m.get('task') or 'sin tarea'}\n  {m['url']}")
        out.append("")

    if facts["spaces"]:
        out.append("## Demos para probar sin instalar nada")
        for s in facts["spaces"][:6]:
            out.append(f"- {s['id']} · ❤ {s.get('likes')}\n  {s['url']}")
        out.append("")

    if facts["datasets"]:
        out.append("## Datasets")
        for d in facts["datasets"][:5]:
            out.append(f"- {d['id']} · ❤ {d.get('likes')}\n  {d['url']}")
        out.append("")

    if facts["papers"]:
        out.append("## Papers del día")
        for p in facts["papers"][:6]:
            out.append(f"- {p['title']} · ▲ {p.get('upvotes')}\n  {p['url']}")
        out.append("")

    if facts["errors"]:
        out.append("## Fallos de la recolección")
        out.extend(f"- {e}" for e in facts["errors"])

    return "\n".join(out).strip() + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    args = ap.parse_args()

    facts = collect(args.date)
    seen = load_seen()
    d = DATA / args.date
    d.mkdir(parents=True, exist_ok=True)
    (d / "facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=2))
    (d / "digest.md").write_text(digest(facts, seen))

    nuevos = [m["id"] for m in facts["models"] + facts["new_models"]]
    save_seen(seen | set(nuevos))
    # stdout = contexto que recibe el agente del cron
    print((d / "digest.md").read_text())


if __name__ == "__main__":
    main()
