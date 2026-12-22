#!/usr/bin/env python3
"""Lista las candidaturas enviadas que ya toca reclamar (>= 6 días)."""
import json, pathlib, datetime as dt

DATA = pathlib.Path.home() / ".hermes/job-search/data/applications.jsonl"
HOY = dt.date.today()

if not DATA.exists():
    raise SystemExit("")

filas = []
for line in DATA.read_text().splitlines():
    line = line.strip()
    if not line:
        continue
    try:
        filas.append(json.loads(line))
    except Exception:
        continue

pend = []
for f in filas:
    if f.get("estado") not in ("enviada", "guardada"):
        continue
    try:
        fecha = dt.date.fromisoformat(f.get("fecha", ""))
    except Exception:
        continue
    dias = (HOY - fecha).days
    if dias >= 6:
        pend.append((dias, f))

if not pend:
    raise SystemExit("")          # nada que reclamar: no se envía nada

pend.sort(key=lambda x: -x[0])
lineas = [f"**Seguimiento de candidaturas** ({HOY.isoformat()})", ""]
for dias, f in pend:
    canal = f.get("canal", "")
    lineas.append(f"- **{f.get('empresa','')}** — {f.get('puesto','')}")
    lineas.append(f"  enviada hace {dias} días · canal: {canal}")
    if f.get("url"):
        lineas.append(f"  {f['url']}")
lineas.append("")
lineas.append("Responde por el mismo canal del envío. Si fue formulario web, no insistas por ahí: busca a la persona en LinkedIn.")
print("\n".join(lineas))
