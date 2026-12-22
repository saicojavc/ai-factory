#!/usr/bin/env python3
"""Latido compartido: constancia de que un job corrió y cumplió su contrato.

Tres estados, porque «terminó sin error» no es «terminó bien»:
  ok    → contrato e invariantes cumplidos
  skip  → corrió y decidió no publicar (festivo, sin datos nuevos); prueba de vida igual
  fail  → corrió y falló; el watchdog lo trata como falta de latido

Solo lo llama el script que cierra el trabajo. Nunca el modelo.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import sys

STATE = pathlib.Path.home() / ".hermes/state/heartbeats.json"


def mark(job: str, status: str = "ok", detail: str = "") -> None:
    if status not in ("ok", "skip", "fail"):
        raise ValueError("status debe ser ok, skip o fail")
    STATE.parent.mkdir(parents=True, exist_ok=True)
    try:
        data = json.loads(STATE.read_text()) if STATE.exists() else {}
    except ValueError:
        data = {}
    entry = data.get(job) or {}
    ahora = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    entry["last"] = status
    entry["last_at"] = ahora
    entry["detail"] = detail[:200]
    entry["pid"] = os.getpid()
    if status in ("ok", "skip"):
        entry["last_ok"] = ahora
    entry["history"] = ((entry.get("history") or []) + [{"t": ahora, "s": status}])[-20:]
    data[job] = entry
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(STATE)


if __name__ == "__main__":
    mark(sys.argv[1] if len(sys.argv) > 1 else "manual",
         sys.argv[2] if len(sys.argv) > 2 else "ok")
    print("latido escrito")
