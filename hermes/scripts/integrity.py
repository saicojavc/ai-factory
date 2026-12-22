#!/usr/bin/env python3
"""Centinela de integridad: detecta que alguien tocó lo que no debía.

No impide escribir (eso requiere chattr como root). Detecta: compara el hash de los ficheros
sensibles contra una línea base y avisa de cualquier cambio. Corre desde systemd, fuera de Hermes.

  integrity.py            # comprueba y avisa de cambios
  integrity.py --seal     # fija la línea base (solo el dueño debería ejecutarlo)
  integrity.py --hashes   # imprime los hashes para compararlos fuera de la máquina
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

HOME = pathlib.Path.home()
HERMES = HOME / ".hermes"
STATE = HERMES / "state/integrity.json"

PROTEGIDOS = [
    HERMES / "config.yaml",
    HERMES / "cron/jobs.json",
    HERMES / "security/trusted.txt",
    HERMES / "security/skillguard.py",
    HERMES / "security/triage.py",
    HOME / ".hermes/Hermes-invest/stock-forecast/risk_limits.json",
]


def sha(p: pathlib.Path) -> str:
    try:
        return hashlib.sha256(p.read_bytes()).hexdigest()
    except OSError as exc:
        return f"ERROR:{exc.__class__.__name__}"


def protegidos() -> list[pathlib.Path]:
    extra = sorted((HERMES / "scripts").glob("*.py")) + sorted((HERMES / "scripts").glob("*.sh"))
    return PROTEGIDOS + extra


def main() -> int:
    ficheros = protegidos()
    actual = {str(p): sha(p) for p in ficheros}

    if "--hashes" in sys.argv:
        for k, v in actual.items():
            print(f"{v[:16]}  {k}")
        return 0

    if "--seal" in sys.argv or not STATE.exists():
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(actual, indent=1))
        print(f"línea base fijada: {len(actual)} ficheros")
        return 0

    try:
        base = json.loads(STATE.read_text())
    except ValueError:
        print("ALERTA: state/integrity.json corrupto; no puedo verificar la integridad.")
        return 0

    cambiados = [k for k, v in actual.items() if base.get(k) != v]
    nuevos = [k for k in actual if k not in base]
    if not cambiados and not nuevos:
        return 0

    print("⚠️ Integridad: ficheros protegidos que cambiaron")
    for k in cambiados[:12]:
        print(f"- {pathlib.Path(k).name}: {base.get(k, '?')[:10]} → {actual[k][:10]}")
    if nuevos:
        print(f"- {len(nuevos)} fichero(s) nuevo(s) en scripts/")
    print("\nSi el cambio no lo hiciste tú, revisa el historial de git y los permisos antes de seguir.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
