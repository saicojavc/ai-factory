#!/usr/bin/env python3
"""Auditoría diaria de skills, sin modelo: el vigilante solo habla cuando hay algo.

Si el barrido está limpio no imprime nada y el cron no entrega mensaje (patrón watchdog).
Si hay hallazgos, imprime el aviso ya redactado: nombres, veredicto, señal concreta y ruta.
"""
from __future__ import annotations

import pathlib
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hb  # noqa: E402
import re
import subprocess
import sys

GUARD = pathlib.Path.home() / ".hermes/security/skillguard.py"


def main() -> int:
    # anatomy-asset trae 32 MB de ejemplos (PNG/GIF) y el escáner se atasca:
    # se le da más margen por skill sin alargar el job entero.
    entorno = {**__import__("os").environ, "SKILLGUARD_TIMEOUT": "420"}
    p = subprocess.run([sys.executable, str(GUARD), "sweep"],
                       capture_output=True, text=True, timeout=1800, env=entorno)
    out = (p.stdout or "").strip()

    if p.returncode == 0:
        hb.mark("sa_audit")
        return 0  # limpio: silencio total

    if p.returncode != 10:
        hb.mark("sa_audit", "fail", f"barrido rc={p.returncode}")
        detalle = (p.stderr or out or "sin salida")[-300:]
        print("⚠️ El barrido de skills falló (no es un hallazgo de seguridad).")
        print(f"Salida: {detalle}")
        return 0

    lines = [l for l in out.splitlines() if l.startswith("- ")]
    if not lines:
        hb.mark("sa_audit", "ok", "hallazgos sin detalle")
        print("⚠️ El barrido reportó hallazgos pero sin detalle. Revisa los informes en")
        print("   ~/.hermes/security/reports/")
        return 0

    print(f"⚠️ {len(lines)} skill(s) con amenazas reales")
    for line in lines[:10]:
        # "- /ruta/a/la/skill: peligroso — señal (n real, m descartado) — /ruta/informe"
        m = re.match(r"- (?P<path>[^:]+):\s*(?P<resto>.+)", line)
        if not m:
            continue
        nombre = m.group("path").rstrip("/").split("/")[-1]
        resto = m.group("resto")
        resto = re.sub(r"\s*\(\d+ real, \d+ descartado\)", "", resto)
        partes = [x.strip() for x in resto.split(" — ")]
        veredicto = partes[0] if partes else "?"
        senal = partes[1] if len(partes) > 1 else ""
        informe = partes[-1] if len(partes) > 2 else ""
        informe = informe.replace(str(pathlib.Path.home()), "~")
        print(f"· {nombre}: {veredicto} — {senal}" + (f"\n  {informe}" if informe else ""))
    if len(lines) > 10:
        print(f"… y {len(lines) - 10} más en ~/.hermes/security/reports/")
    print("\nAbre el informe antes de seguir usando la skill, o desinstálala.")
    hb.mark("sa_audit", "ok", f"{len(lines)} hallazgo(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
