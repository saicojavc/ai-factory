import json, urllib.request, concurrent.futures as cf

CAND = ["reeftechnology", "reef", "papainc", "papa", "shipmonk", "moonpay", "openstore", "novo",
        "magicleap", "yugalabs", "onchainstudios", "taxfyle", "kaseya", "brightline", "virginvoyages",
        "bolderapps", "appluex", "teckpert", "kubikware", "sdsol", "lowcodeagency", "savagedigital",
        "netfluence", "revelo", "spectrum", "ryder", "autonation", "lennar", "adt", "univision",
        "televisaunivision", "nbcuniversal", "telemundo", "carnival", "ncl", "royalcaribbean",
        "ceg", "ultimate", "ukg", "chewy", "citadel", "point72", "millennium", "kaseya1", "kaseya2"]

UA = {"User-Agent": "Mozilla/5.0"}
def get(url, timeout=15):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(2000000).decode("utf-8", "ignore")
    except Exception:
        return None

def gh(tok):
    raw = get(f"https://boards-api.greenhouse.io/v1/boards/{tok}/jobs")
    if not raw or not raw.startswith("{"):
        return None
    try:
        d = json.loads(raw)
    except Exception:
        return None
    jobs = d.get("jobs", [])
    if not jobs:
        return None
    return [(j["title"], (j.get("location") or {}).get("name", ""), j.get("absolute_url", "")) for j in jobs]

def lever(tok):
    raw = get(f"https://api.lever.co/v0/postings/{tok}?mode=json")
    if not raw or not raw.startswith("["):
        return None
    try:
        d = json.loads(raw)
    except Exception:
        return None
    if not d:
        return None
    return [(j.get("text", ""), (j.get("categories") or {}).get("location", "") or "", j.get("hostedUrl", "")) for j in d]

def ashby(tok):
    raw = get(f"https://api.ashbyhq.com/posting-api/job-board/{tok}")
    if not raw or not raw.startswith("{"):
        return None
    try:
        d = json.loads(raw)
    except Exception:
        return None
    jobs = d.get("jobs", [])
    if not jobs:
        return None
    return [(j.get("title", ""), j.get("location", "") or "", j.get("jobUrl", "")) for j in jobs]

def revisar(tok):
    for nombre, fn in (("greenhouse", gh), ("lever", lever), ("ashby", ashby)):
        r = fn(tok)
        if r:
            return tok, nombre, r
    return None

MOVIL = ("android", "kotlin", "flutter", "mobile", "ios", "swift", "react native")
FL = ("miami", "florida", "fl,", "coral gables", "doral", "brickell", "fort lauderdale", "plantat", "weston", "hybrid", "remote")

hits = []
with cf.ThreadPoolExecutor(max_workers=12) as ex:
    for res in ex.map(revisar, CAND):
        if not res:
            continue
        tok, ats, jobs = res
        mov = [j for j in jobs if any(k in j[0].lower() for k in MOVIL)]
        print(f"\n### {tok} ({ats}) — {len(jobs)} vacantes, {len(mov)} móviles")
        for t, loc, url in mov[:6]:
            marca = "★" if any(k in loc.lower() for k in FL) else " "
            print(f"  {marca} {t[:50]:<50} | {loc[:35]:<35} | {url[:70]}")
        hits.append({"token": tok, "ats": ats, "total": len(jobs), "moviles": mov})

json.dump(hits, open("/home/jorge/.hermes/job-search/data/ats-miami.json", "w"), ensure_ascii=False, indent=1)
print("\nempresas con board:", len(hits))
