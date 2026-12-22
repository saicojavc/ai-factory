#!/usr/bin/env python3
"""Radar diario de licitaciones federales de software (SAM.gov, endpoint público).

Para cron no_agent: imprime el mensaje que se entrega tal cual. Sin tokens ni API key.
Filtra por NAICS de programación/IT, solo avisos accionables, y prioriza Florida.
Estado en ~/.hermes/state/sam-radar.json
"""
import json, pathlib, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

STATE = pathlib.Path.home()/".hermes/state/sam-radar.json"
BASE = "https://sam.gov/api/prod/sgs/v1/search/"
NAICS = ["541511", "541512", "541519"]
TIPOS = {"Solicitation", "Combined Synopsis/Solicitation", "Presolicitation", "Sources Sought"}
RUIDO = __import__("re").compile(
    r"\b(parts?|locker|hardware|license renewal|renewal|people ?soft|oracle|sap\b|servicenow|"
    r"asset management|maintenance of|printer|toner|copier|furniture|janitorial|custodial)\b", __import__("re").I)
DIAS = 5


def buscar(naics):
    qs = urllib.parse.urlencode({
        "index": "opp", "isActive": "true", "sort": "-modifiedDate",
        "size": "100", "naics": naics,
    })
    req = urllib.request.Request(BASE + "?" + qs, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    return (d.get("_embedded") or {}).get("results") or []


def main():
    state = {"seen": {}}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text())
        except Exception:
            pass
    seen = state.get("seen", {})
    corte = (datetime.now(timezone.utc) - timedelta(days=DIAS)).isoformat()
    hoy = time.strftime("%Y-%m-%d")

    nuevos, total = {}, 0
    for n in NAICS:
        try:
            res = buscar(n)
        except Exception:
            continue
        for r in res:
            total += 1
            oid = r.get("_id")
            if not oid or oid in seen or oid in nuevos:
                continue
            if not r.get("isActive"):
                continue
            tipo = (r.get("type") or {}).get("value") or ""
            if tipo not in TIPOS:
                continue
            if RUIDO.search(r.get("title") or ""):
                continue
            pub = r.get("publishDate") or ""
            if pub and pub < corte:
                continue
            pop = r.get("placeOfPerformance") or [{}]
            st = (pop[0] or {}).get("state") if isinstance(pop, list) and pop else None
            r["_st"] = st or ""
            nuevos[oid] = r

    for oid in nuevos:
        seen[oid] = hoy
    hace60 = (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")
    state["seen"] = {k: v for k, v in seen.items() if v >= hace60}
    if len(state["seen"]) > 3000:
        state["seen"] = dict(sorted(state["seen"].items(), key=lambda kv: kv[1], reverse=True)[:2000])
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, ensure_ascii=False))

    if not nuevos:
        print(f"🏛️ Radar SAM.gov — {hoy}: 0 licitaciones nuevas en software ({total} revisadas, NAICS 541511/541512/541519).")
        return

    fl = [x for x in nuevos.values() if x.get("_st") == "FL"]
    resto = [x for x in nuevos.values() if x.get("_st") != "FL"]
    lineas = [f"🏛️ **Radar SAM.gov — {hoy}**", ""]
    if fl:
        lineas.append("**En Florida:**")
        for r in fl:
            lineas.append(f"• **{(r.get('title') or '').strip()[:90]}** — {(r.get('type') or {}).get('value')}")
            ag = " > ".join(o.get("name", "") for o in (r.get("organizationHierarchy") or [])[-2:])
            resp = (r.get("responseDate") or "")[:10] or "sin fecha"
            lineas.append(f"  {ag} · cierra {resp}")
            lineas.append(f"  https://sam.gov/opp/{r['_id']}/view")
        lineas.append("")
    if resto:
        lineas.append(f"**Otras ({len(resto)}):**")
        for r in resto[:6]:
            lineas.append(f"• {(r.get('title') or '').strip()[:80]} — {(r.get('_st') or 'EE.UU.')} · https://sam.gov/opp/{r['_id']}/view")
        lineas.append("")
    lineas.append(f"_{len(nuevos)} nueva(s) · {total} revisadas · para pujar hace falta UEI activo en SAM.gov_")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
