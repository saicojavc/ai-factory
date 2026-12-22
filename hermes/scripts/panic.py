#!/usr/bin/env python3
"""Botón de pánico: para todo lo que corre solo, sin depender de Hermes.

  panic.py --dry-run   # enseña qué haría, sin tocar nada
  panic.py             # pausa todos los cron activos y lo anota
  panic.py --resume    # devuelve al estado anterior

No borra nada y no toca límites de riesgo: solo pausa y reanuda jobs.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import subprocess
import sys

HERMES = pathlib.Path.home() / ".hermes"
JOBS = HERMES / "cron/jobs.json"
STATE = HERMES / "state/panic.json"


def load_jobs() -> list[dict]:
    d = json.loads(JOBS.read_text())
    return d["jobs"] if isinstance(d, dict) else d


def hermes(*args: str) -> tuple[int, str]:
    p = subprocess.run(["hermes", "cron", *args], capture_output=True, text=True, timeout=120)
    return p.returncode, (p.stdout or p.stderr).strip()


def pausar(dry: bool) -> int:
    activos = [j for j in load_jobs() if j.get("enabled", True)]
    print(f"{len(activos)} job(s) activos:")
    for j in activos:
        print(f"  · {j['name']} ({j['id']})")
    if dry:
        print("\n(dry-run: no he tocado nada)")
        return 0
    hechos = []
    for j in activos:
        rc, out = hermes("pause", j["id"])
        print(f"  {'ok' if rc == 0 else 'FALLO'} pause {j['name']}")
        if rc == 0:
            hechos.append({"id": j["id"], "name": j["name"]})
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"paused_at": dt.datetime.now().isoformat(timespec="seconds"),
                                 "jobs": hechos}, indent=1))
    print(f"\nPausados {len(hechos)}. Para volver: panic.py --resume")
    return 0


def reanudar() -> int:
    if not STATE.exists():
        print("No hay nada pausado por el pánico.")
        return 0
    st = json.loads(STATE.read_text())
    for j in st.get("jobs", []):
        rc, _ = hermes("resume", j["id"])
        print(f"  {'ok' if rc == 0 else 'FALLO'} resume {j['name']}")
    STATE.unlink()
    print("Reanudado.")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if "--resume" in args:
        return reanudar()
    return pausar(dry="--dry-run" in args)


if __name__ == "__main__":
    sys.exit(main())
