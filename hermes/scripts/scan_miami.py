import json, re, pathlib, urllib.request, ssl, concurrent.futures as cf

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
DATA = pathlib.Path.home() / ".hermes/job-search/data/places-miami.json"
empresas = json.loads(DATA.read_text())

ATS = re.compile(r"(boards\.greenhouse\.io|jobs\.lever\.co|jobs\.ashbyhq\.com|apply\.workable\.com|"
                 r"ats\.rippling\.com|[\w-]+\.teamtailor\.com|recruitee\.com|breezy\.hr|jobs\.smartrecruiters\.com|"
                 r"careers\.|jobs\.|workday|icims|bamboohr|jobvite|personio|join\.com)", re.I)

def traer(url, t=12):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=t, context=ctx) as r:
            raw = r.read(400000)
            return r.geturl(), raw.decode("utf-8", "ignore")
    except Exception:
        return None, ""

def revisar(f):
    dom = f["dominio"]
    if not dom:
        return None
    url = f["web"] if f["web"].startswith("http") else "https://" + dom
    final, html = traer(url)
    if not html:
        final, html = traer("http://" + dom)
    if not html:
        return {**f, "estado": "caída"}
    low = html.lower()
    titulo = (re.search(r"<title[^>]*>([^<]{0,120})", html, re.I) or [None, ""])[1].strip()
    movil = [k for k in ("android", "kotlin", "flutter", "ios", "swift", "react native") if k in low]
    ats = sorted(set(m.group(0) for m in ATS.finditer(html)))
    linkedin = bool(re.search(r"linkedin\.com/company", low))
    enlaces = re.findall(r'href="([^"]*(?:career|jobs|join|empleo|trabaja)[^"]*)"', html, re.I)
    return {**f, "estado": "viva", "titulo": titulo, "movil": movil, "ats": ats[:3],
            "linkedin": linkedin, "careers_links": sorted(set(e for e in enlaces if not ATS.search(e)))[:3]}

res = []
with cf.ThreadPoolExecutor(max_workers=10) as ex:
    for r in ex.map(revisar, empresas):
        if r:
            res.append(r)
            print(f"{r['estado']:<7} {r['dominio'][:32]:<32} movil={','.join(r.get('movil', []))[:28]:<28} ats={len(r.get('ats', []))}")

pathlib.Path.home().joinpath(".hermes/job-search/data/places-miami-scan.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
print("\ntotal revisadas:", len(res), "| vivas:", sum(1 for r in res if r["estado"] == "viva"))
print("con ATS:", sum(1 for r in res if r.get("ats")))
print("con móvil declarado:", sum(1 for r in res if r.get("movil")))
