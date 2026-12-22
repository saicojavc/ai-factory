#!/usr/bin/env python3
"""Radar diario de empleo en Miami: Android/Mobile + oficina (data entry, admin, IT support).

Para cron no_agent: imprime el mensaje que se entrega tal cual. Sin tokens.
Estado de vistos en ~/.hermes/state/job-radar.json
Uso: job_radar.py [--dry]   (--dry no escribe el estado)
"""
import json, pathlib, re, subprocess, sys, time

HOME = pathlib.Path.home()
ROOT = HOME / "ai-job-search"
BUN = HOME / ".bun/bin/bun"
CLI = ".agents/skills/linkedin-search/cli/src/cli.ts"
STATE = HOME / ".hermes/state/job-radar.json"

LOCS = ["Miami, Florida, United States", "Miami-Fort Lauderdale Area, Florida, United States"]

JEFE = re.compile(r"\b(senior|sr\.?|principal|staff|lead|leader|director|head|vp|chief|manager|architect|supervisor|head of)\b", re.I)

CATEGORIAS = [
    {
        "id": "tech",
        "titulo": "Android / Mobile",
        "queries": [
            "android developer", "android engineer", "kotlin developer",
            "jetpack compose", "flutter developer", "mobile developer",
            "react native developer",
        ],
        "incluye": re.compile(r"\b(android|mobile|ios|flutter|kotlin|jetpack|react\s*native|app developer)\b", re.I),
        "excluye": re.compile(r"\b(pharmacy|nurse|deckhand|steward|technician|operator|planner|accountant|counsel|clerk|driver|welder|mechanic|product owner|product manager|scrum|business analyst)\b", re.I),
    },
    {
        "id": "office",
        "titulo": "Oficina / IT support",
        "queries": [
            "data entry clerk", "administrative assistant", "office assistant",
            "billing clerk", "medical records clerk", "IT support technician",
            "help desk technician", "desktop support technician", "document control clerk",
            "claims processor", "file clerk", "intake coordinator",
        ],
        "incluye": re.compile(
            r"\b(data entry|administrative|admin assistant|office assistant|office coordinator|office clerk|"
            r"billing|medical records|records clerk|file clerk|document|"
            r"it support|help desk|helpdesk|service desk|desktop support|technical support|tech support|"
            r"support technician|support specialist|endpoint|claims|unit clerk|intake|"
            r"scheduling|inventory clerk|purchasing|accounting clerk|bookkeep|contracts|compliance clerk|"
            r"credentialing|transcription|scanning|indexing|receptionist)\b", re.I),
        # sin cara al público ni teléfono
        "excluye": re.compile(
            r"\b(receptionist|front desk|front office|customer service|customer support|call center|"
            r"cashier|sales|retail|hostess|server|barista|patient access|patient registration|"
            r"nurse|nursing|clinical|pharmacy|driver|warehouse|security|janitor|clerk ii?i? ?-? ?cuban)\b", re.I),
    },
]


def buscar(q, loc):
    try:
        out = subprocess.run(
            [str(BUN), "run", CLI, "search", "-q", q, "-l", loc, "--jobage", "2", "--limit", "15", "--format", "json"],
            capture_output=True, text=True, timeout=120, cwd=ROOT)
        d = json.loads(out.stdout or "{}")
        return d.get("results") or []
    except Exception:
        return []


def main(dry=False):
    state = {"seen": {}}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text())
        except Exception:
            pass
    seen = state.get("seen", {})

    resultados = {}   # cat -> {jid: job}
    vistos_hoy, jefes = set(), 0
    for cat in CATEGORIAS:
        nuevos, ya = {}, set()
        for q in cat["queries"]:
            for loc in LOCS:
                for j in buscar(q, loc):
                    jid = str(j.get("id") or "")
                    if not jid:
                        continue
                    vistos_hoy.add(jid)
                    if jid in seen or jid in nuevos:
                        continue
                    titulo = (j.get("title") or "").strip()
                    if not cat["incluye"].search(titulo) or cat["excluye"].search(titulo):
                        continue
                    if JEFE.search(titulo):
                        jefes += 1
                        continue
                    clave = (re.sub(r"[^a-z ]", "", titulo.lower()).strip(), (j.get("company") or "").lower())
                    if clave in ya:
                        continue
                    ya.add(clave)
                    nuevos[jid] = j
        resultados[cat["id"]] = nuevos

    hoy = time.strftime("%Y-%m-%d")
    total_nuevos = sum(len(v) for v in resultados.values())
    for v in resultados.values():
        for jid in v:
            seen[jid] = hoy
    if not dry:
        hace60 = time.strftime("%Y-%m-%d", time.localtime(time.time() - 60 * 86400))
        state["seen"] = {k: v for k, v in seen.items() if v >= hace60}
        if len(state["seen"]) > 2000:
            state["seen"] = dict(sorted(state["seen"].items(), key=lambda kv: kv[1], reverse=True)[:1500])
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(state, ensure_ascii=False))

    lineas = []
    if total_nuevos:
        lineas.append(f"🎯 **Radar de empleo — {hoy}**")
        lineas.append("")
        for cat in CATEGORIAS:
            nuevos = resultados[cat["id"]]
            if not nuevos:
                continue
            lineas.append(f"**{cat['titulo']}** ({len(nuevos)})")
            for j in sorted(nuevos.values(), key=lambda x: (x.get("date") or ""), reverse=True):
                tit = (j.get("title") or "").replace("*", "").strip()
                emp = (j.get("company") or "").strip()
                loc = (j.get("location") or "").strip()
                lineas.append(f"• **{tit}** — {emp} ({loc})")
                lineas.append(f"  {j.get('url')}")
            lineas.append("")
        lineas.append(f"_{total_nuevos} nueva(s) · {len(vistos_hoy)} ofertas revisadas · mobile + oficina/IT support_")
        if jefes:
            lineas.append(f"_(Filtradas {jefes} de senior/manager.)_")
    else:
        lineas.append(f"🛰️ Radar de empleo — {hoy}: 0 nuevas ({len(vistos_hoy)} ofertas revisadas, nada nuevo).")
    print("\n".join(lineas))


if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
