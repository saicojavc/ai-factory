#!/usr/bin/env python3
"""Busca puestos de oficina/back office en Miami en portales con API estable.

Filtra por titulo (clerical, data entry, records, billing...) y ubicacion Miami-Dade.
Excluye lo que no sirve: enfermeria, recepcion, almacen, conduccion, direccion.
Salida: texto listo para enviar. Si no hay nada nuevo, no imprime nada.
"""
import json, urllib.request, urllib.error, re, pathlib, datetime as dt

VISTOS = pathlib.Path.home() / ".hermes/job-search/data/oficina_vistos.json"

INCLUIR = re.compile(
    r"clerk|data entry|records|documentation|billing|accounts payable|accounts receivable|"
    r"order entry|office assistant|office coordinator|office clerk|administrative assistant|"
    r"back office|intake|indexing|scanning|file clerk|operations clerk",
    re.I)
EXCLUIR = re.compile(
    r"nurse|nursing|receptionist|front desk|driver|warehouse|technician|manager|director|"
    r"attorney|paralegal|counsel|physician|medical assistant|cna|pharmac|surgical|"
    r"registered|supervisor|coordinator of|intern|student|fellow",
    re.I)
LUGAR = re.compile(r"miami|doral|kendall|hialeah|medley|miami lakes|palmetto|coral gables|homestead|miami beach", re.I)

GREENHOUSE = ["surgerypartners", "centrumhealth", "perryellisinternational", "kaseya", "flexport"]
WORKABLE = ["kubicki-draper", "one-park-financial", "nationsecurity", "veracross", "whizz",
            "miami-family-law-group", "high-end-hiring-3"]
LEVER = ["murgadoautomotive", "betr"]
BAMBOO = [("antillean", 153)]


def pedir(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def greenhouse(board):
    out = []
    try:
        for j in pedir(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs").get("jobs", []):
            loc = (j.get("location") or {}).get("name", "") or ""
            out.append((j.get("title", ""), board, loc, j.get("absolute_url", ""),
                        j.get("updated_at", "")[:10]))
    except Exception:
        pass
    return out


def workable(acc):
    out = []
    try:
        d = pedir(f"https://apply.workable.com/api/v1/widget/accounts/{acc}?details=true")
        vistos = set()
        for j in d.get("jobs", []):
            sc = j.get("shortcode")
            if sc in vistos:
                continue
            vistos.add(sc)
            loc = j.get("location") or {}
            ciudad = ", ".join(x for x in [loc.get("city"), loc.get("region")] if x)
            out.append((j.get("title", ""), acc, ciudad, j.get("url") or f"https://apply.workable.com/j/{sc}",
                        (j.get("published_on") or "")[:10]))
    except Exception:
        pass
    return out


def lever(acc):
    out = []
    try:
        for p in pedir(f"https://api.lever.co/v0/postings/{acc}?mode=json"):
            cats = p.get("categories") or {}
            out.append((p.get("text", ""), acc, cats.get("location", "") or "", p.get("hostedUrl", ""), ""))
    except Exception:
        pass
    return out


def principal():
    filas = []
    for b in GREENHOUSE:
        filas += greenhouse(b)
    for w in WORKABLE:
        filas += workable(w)
    for l in LEVER:
        filas += lever(l)

    vistos = json.loads(VISTOS.read_text()) if VISTOS.exists() else []
    set_vistos = set(vistos)
    nuevos = []
    for titulo, empresa, lugar, url, fecha in filas:
        if not titulo or not url:
            continue
        if EXCLUIR.search(titulo) or not INCLUIR.search(titulo):
            continue
        if not LUGAR.search(lugar):
            continue
        clave = f"{empresa}|{titulo}|{lugar}"
        if clave in set_vistos:
            continue
        nuevos.append((empresa, titulo, lugar, fecha, url))
        vistos.append(clave)

    VISTOS.parent.mkdir(parents=True, exist_ok=True)
    VISTOS.write_text(json.dumps(sorted(set(vistos)), indent=0))

    if not nuevos:
        return
    print(f"**Oficina / back office en Miami — {dt.date.today().isoformat()}**\n")
    for empresa, titulo, lugar, fecha, url in sorted(nuevos):
        print(f"- **{titulo}** — {empresa} · {lugar}" + (f" · {fecha}" if fecha else ""))
        print(f"  {url}")


if __name__ == "__main__":
    principal()
