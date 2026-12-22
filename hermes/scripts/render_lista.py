import json, pathlib, re

scan = json.loads((pathlib.Path.home() / ".hermes/job-search/data/places-miami-scan.json").read_text())
por_dom = {r["dominio"]: r for r in scan if r.get("dominio")}

# Agencias/estudios locales que valen (móvil o web, vivas, con algo de estructura)
ELEGIDAS = ["bolderapps.com", "sdsol.com", "appluex.com", "kubikware.com", "teckpert.com",
            "netfluencecorp.com", "revelo.com", "lowcode.agency", "savagesolutions.io",
            "26loc.com", "techrev.us", "lansight.com", "slatetechs.com", "fastcloudconsulting.com",
            "gvmtechnologies.com", "cenango.com", "marotino.com", "appingine.com", "appicoders.com",
            "jafton.com", "flutterdevs.com", "sapphiresolutions.net", "agileinfoways.com"]

lineas = []
for d in ELEGIDAS:
    r = por_dom.get(d)
    if not r:
        continue
    movil = ", ".join(r.get("movil", [])) or "—"
    careers = r.get("careers_links", [])
    lineas.append(f"| {r['nombre'][:40]} | {r['direccion'][:52]} | {d} | {movil} | {careers[0][:40] if careers else '—'} |")

print("\n".join(lineas))
print("\n--- total con datos:", len(lineas))
