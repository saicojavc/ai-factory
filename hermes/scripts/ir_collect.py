#!/usr/bin/env python3
"""Prepara el radar semanal: qué está visto, qué ángulos tocan y qué se acaba de lanzar.

Determinista y sin modelo. Imprime un JSON pequeño para que el agente solo tenga que buscar,
juzgar y escribir. Rota los ángulos para que el informe no repita el mismo mercado cada semana.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hb  # noqa: E402
import urllib.request

HOME = pathlib.Path.home()
BASE = HOME / ".hermes/income-radar"
IDEAS = BASE / "ideas.jsonl"
ROT = BASE / "rotation.json"
MAX_SEEN = 40

ANGLES = [
    "property management y condominios en Miami-Dade",
    "contratistas y permisos (ventanas de impacto, techos, HVHZ)",
    "clínicas y estética (med spa, dental) con captación por WhatsApp",
    "logística y comercio LATAM-Florida (forwarders, aduanas)",
    "inmobiliaria y escrow: back office que hoy es Excel",
    "restaurantes y franquicias pequeñas: inventario, turnos, márgenes",
    "servicios legales de inmigración y notaría",
    "marinas, náutica y talleres: órdenes de trabajo y repuestos",
    "seguros y claims: extracción de documentos y seguimiento",
    "turismo y alquiler vacacional: limpieza, check-in, mantenimiento",
]


def seen_slugs() -> list[str]:
    if not IDEAS.exists():
        return []
    out = []
    for line in IDEAS.read_text().splitlines():
        try:
            out.append(json.loads(line).get("slug", ""))
        except ValueError:
            continue
    return [s for s in out if s][-MAX_SEEN:]


def next_angles(n: int = 3) -> list[str]:
    state = {}
    if ROT.exists():
        try:
            state = json.loads(ROT.read_text())
        except ValueError:
            state = {}
    i = int(state.get("index", 0)) % len(ANGLES)
    picked = [ANGLES[(i + k) % len(ANGLES)] for k in range(n)]
    ROT.parent.mkdir(parents=True, exist_ok=True)
    ROT.write_text(json.dumps({"index": (i + n) % len(ANGLES), "updated": dt.date.today().isoformat()}))
    return picked


def hn_headlines(limit: int = 6) -> list[dict]:
    """Lo que se está lanzando hoy (API pública, sin clave). Si falla, se omite."""
    try:
        with urllib.request.urlopen("https://hacker-news.firebaseio.com/v0/topstories.json",
                                    timeout=10) as r:
            ids = json.load(r)[:limit]
        items = []
        for sid in ids:
            with urllib.request.urlopen(
                    f"https://hacker-news.firebaseio.com/v0/item/{sid}.json", timeout=8) as r:
                it = json.load(r)
            title = (it.get("title") or "")[:120]
            if title:
                items.append({"t": title, "score": it.get("score", 0),
                              "url": it.get("url") or f"https://news.ycombinator.com/item?id={sid}"})
        return items
    except Exception:
        return []


def main() -> int:
    today = dt.date.today().isoformat()
    (BASE / "reports").mkdir(parents=True, exist_ok=True)
    print(json.dumps({
        "date": today,
        "report_path": str(BASE / "reports" / f"{today}.md"),
        "ideas_file": str(IDEAS),
        "seen_slugs": seen_slugs(),
        "angles_this_week": next_angles(),
        "launching_today": hn_headlines(),
    }, ensure_ascii=False))
    hb.mark("ir_collect")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
