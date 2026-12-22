#!/usr/bin/env python3
"""Mensaje semanal de «sigo vivo» y tabla de cobertura de latidos.

Deja ver qué jobs NO tienen latido: un job sin latido es un punto ciego, no un job sano.
Incluye la huella de los ficheros protegidos para compararla con la copia de fuera de la máquina.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

HERMES = pathlib.Path.home() / ".hermes"
HB = HERMES / "state/heartbeats.json"

# job del cron → (script que deja su latido, horario); None = punto ciego
COBERTURA = {
    "stock-forecast": ("sf_daily", "L-V 17:00"),
    "cartera-1710": ("pf_report", "L-V 17:10"),
    "libro-1730": ("tr_report", "L-V 17:30"),
    "skill-audit": ("sa_audit", "diario 06:30"),
    "income-radar": ("ir_collect", "lunes 08:00"),
    "Radar Hugging Face": (None, "diario 08:30"),
    "asist-news": ("asist_news", "diario 09:00"),
    "asist-jobs": ("asist_jobs", "L-V 09:10"),
    "asist-week": ("asist_vault_week", "domingo 18:00"),
    "asist-watch": ("asist_watch", "cada 10 min"),
    "asist-health": ("asist_healthcheck", "cada 10 min"),
    "asist-backup": ("asist_backup", "diario 23:00"),
}


def main() -> int:
    jobs = json.loads((HERMES / "cron/jobs.json").read_text())["jobs"]
    activos = {j["name"] for j in jobs if j.get("enabled", True)}
    latidos = json.loads(HB.read_text()) if HB.exists() else {}

    lineas = [f"✅ El agente sigue vivo · {len(activos)} jobs activos de {len(jobs)}", ""]
    cubiertos, ciegos = [], []
    for nombre, (hb_key, cuando) in COBERTURA.items():
        if nombre not in activos:
            continue
        reg = (latidos.get(hb_key) or {}) if hb_key else {}
        estado = reg.get("last", "—") if hb_key else "SIN LATIDO"
        sello = (reg.get("last_ok") or "")[:16].replace("T", " ")
        fila = f"· {nombre:20} {cuando:13} latido: {estado:9} {sello}"
        (cubiertos if hb_key else ciegos).append(fila)

    lineas += cubiertos
    if ciegos:
        lineas += ["", "⚠️ Sin latido (si se rompen, nadie se entera):"] + ciegos

    out = subprocess.run([sys.executable, str(HERMES / "scripts/integrity.py"), "--hashes"],
                         capture_output=True, text=True).stdout.strip().splitlines()
    lineas += ["", "Huella de los ficheros protegidos (compárala con tu copia de fuera):"]
    lineas += [l for l in out if any(k in l for k in ("config.yaml", "jobs.json", "risk_limits.json",
                                                      "trusted.txt", "skillguard.py"))]
    print("\n".join(lineas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
