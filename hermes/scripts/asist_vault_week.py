#!/usr/bin/env python3
"""Lista lo que cambió en el vault de Obsidian en los últimos 7 días (solo librería estándar).

Es el script previo del cron de "resumen semanal": Hermes recibe esta lista y escribe
la nota 60-Resumenes/AAAA-Wnn.md. Si no hubo cambios, {"wakeAgent": false}.
El vault se toma de OBSIDIAN_VAULT_PATH o de ~/Obsidian/SegundoCerebro.
"""
import os
import re
import time
from datetime import datetime

def _vault_path():
    if os.environ.get("OBSIDIAN_VAULT_PATH"):
        return os.path.expanduser(os.environ["OBSIDIAN_VAULT_PATH"])
    home = os.path.expanduser(os.environ.get("ASIST_HOME", "~/asistente"))
    try:  # lo escribe install.sh con la ruta elegida
        p = open(f"{home}/config/vault_path.txt", encoding="utf-8").read().strip()
        if p:
            return os.path.expanduser(p)
    except OSError:
        pass
    return os.path.expanduser("~/Obsidian/SegundoCerebro")


VAULT = _vault_path()
SKIP_DIRS = {".obsidian", ".trash", "90-Plantillas", "60-Resumenes"}
DAYS = 7


def preview(path):
    try:
        txt = open(path, encoding="utf-8").read()
    except OSError:
        return ""
    txt = re.sub(r"^---\n.*?\n---\n", "", txt, flags=re.S)
    m = re.search(r"^#\s+(.+)$", txt, re.M)
    first = m.group(1).strip() if m else re.sub(r"\s+", " ", txt).strip()[:120]
    return first[:120]


def main():
    cutoff = time.time() - DAYS * 86400
    rows = []
    for root, dirs, files in os.walk(VAULT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith(".md"):
                p = os.path.join(root, f)
                mt = os.path.getmtime(p)
                if mt >= cutoff:
                    rows.append((mt, os.path.relpath(p, VAULT)))
    if not rows:
        print('{"wakeAgent": false}')
        return
    iso = datetime.now().isocalendar()
    print(f"SEMANA {iso.year}-W{iso.week:02d} — {len(rows)} notas modificadas en {DAYS} días (vault: {VAULT})\n")
    for mt, rel in sorted(rows, reverse=True)[:80]:
        print(f"- {rel} ({datetime.fromtimestamp(mt):%m-%d}) :: {preview(os.path.join(VAULT, rel))}")
    print(f"\nNota de salida sugerida: 60-Resumenes/{iso.year}-W{iso.week:02d}.md")


if __name__ == "__main__":
    main()

# ── latido (añadido 2026-11-03): prueba de que este job corrió y terminó ──
try:
    import pathlib as _pl
    import sys as _sys
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
    import hb as _hb
    _hb.mark("asist_vault_week")
except Exception:  # un fallo del latido nunca debe tumbar el job
    pass
