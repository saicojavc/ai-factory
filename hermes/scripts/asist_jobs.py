#!/usr/bin/env python3
"""Buscador de ofertas (solo librería estándar).

Fuentes:
  - APIs/feeds públicos de empleo remoto (Remotive, RemoteOK, We Work Remotely)
  - Páginas de empleo de empresas locales: detecta CAMBIOS en el texto de la página
    (solo funciona en páginas con HTML estático; las que cargan con JavaScript no)

Imprime ofertas NUEVAS que cumplan los filtros; si no hay nada, {"wakeAgent": false}.
Config: ~/asistente/config/jobs.json
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from html import unescape

HOME = os.path.expanduser(os.environ.get("ASIST_HOME", "~/asistente"))
CONF = f"{HOME}/config/jobs.json"
STATE = f"{HOME}/data/jobs_state.json"
LOG = f"{HOME}/logs/jobs.log"
UA = "Mozilla/5.0 (X11; Linux x86_64) asistente-hermes/1.0"


def log(msg):
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now().isoformat(timespec='seconds')} {msg}\n")
    except OSError:
        pass


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def text_of(html):
    html = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", html)
    html = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", unescape(html)).strip()


def remotive(cfg):
    out = []
    for term in cfg["keywords_any"][:3]:
        data = json.loads(get(f"https://remotive.com/api/remote-jobs?category=software-dev&search={urllib.request.quote(term)}"))
        for j in data.get("jobs", []):
            out.append({"id": f"remotive:{j['id']}", "title": j["title"], "company": j["company_name"],
                        "location": j.get("candidate_required_location", ""), "url": j["url"],
                        "tags": " ".join(j.get("tags", []))})
    return out


def remoteok(cfg):
    data = json.loads(get("https://remoteok.com/api"))
    out = []
    for j in data:
        if not isinstance(j, dict) or "position" not in j:
            continue
        out.append({"id": f"remoteok:{j.get('id')}", "title": j["position"], "company": j.get("company", ""),
                    "location": j.get("location", ""), "url": j.get("url", ""),
                    "tags": " ".join(j.get("tags", []))})
    return out


def wwr(cfg):
    root = ET.fromstring(get("https://weworkremotely.com/categories/remote-programming-jobs.rss"))
    out = []
    for it in root.iter("item"):
        t = (it.findtext("title") or "").strip()
        company, _, title = t.partition(": ")
        out.append({"id": f"wwr:{it.findtext('guid') or it.findtext('link')}", "title": title or t,
                    "company": company if title else "", "location": (it.findtext("region") or ""),
                    "url": it.findtext("link") or "", "tags": text_of(it.findtext("description") or "")[:300]})
    return out


SOURCES = {"remotive": remotive, "remoteok": remoteok, "wwr": wwr}


def wanted(job, cfg):
    blob = f"{job['title']} {job['tags']}".lower()
    if not any(k.lower() in blob for k in cfg["keywords_any"]):
        return False
    if any(k.lower() in blob for k in cfg.get("keywords_exclude", [])):
        return False
    loc = (job.get("location") or "").lower()
    ok = [x.lower() for x in cfg.get("remote_locations_ok", [])]
    return (not loc) or any(x in loc for x in ok)


def main():
    cfg = json.load(open(CONF, encoding="utf-8"))
    try:
        st = json.load(open(STATE, encoding="utf-8"))
    except (OSError, ValueError):
        st = {}
    seen = st.setdefault("seen", {})
    pages = st.setdefault("pages", {})
    new_jobs, changed, errors = [], [], []

    for name, enabled in cfg.get("sources", {}).items():
        if not enabled or name not in SOURCES:
            continue
        try:
            for j in SOURCES[name](cfg):
                if j["id"] in seen:
                    continue
                if wanted(j, cfg):
                    new_jobs.append(j)
                seen[j["id"]] = int(time.time())  # también marca los descartados
        except Exception as e:  # noqa: BLE001
            errors.append(f"{name}: {type(e).__name__}")
            log(f"FALLO fuente {name}: {e!r}")

    for p in cfg.get("career_pages", []):
        if not p.get("enabled", True):
            continue
        try:
            body = text_of(get(p["url"]).decode("utf-8", "replace"))
            h = hashlib.sha1(body.encode()).hexdigest()
            old = pages.get(p["name"])
            pages[p["name"]] = h
            if old and old != h:
                changed.append(p)
            elif not old:
                log(f"página registrada por primera vez: {p['name']} ({len(body)} caracteres)")
                if len(body) < 500:
                    errors.append(f"{p['name']}: poco texto (¿carga con JavaScript?)")
        except Exception as e:  # noqa: BLE001
            errors.append(f"{p['name']}: {type(e).__name__}")
            log(f"FALLO página {p['name']}: {e!r}")

    cutoff = time.time() - 60 * 86400
    st["seen"] = {k: v for k, v in seen.items() if v >= cutoff}
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    tmp = STATE + ".tmp"
    json.dump(st, open(tmp, "w", encoding="utf-8"))
    os.replace(tmp, STATE)

    if not new_jobs and not changed:
        log(f"sin novedades; errores={errors}")
        print('{"wakeAgent": false}')
        return

    lines = [f"OFERTAS NUEVAS ({len(new_jobs)}) y PÁGINAS CON CAMBIOS ({len(changed)}) — {datetime.now():%Y-%m-%d}", ""]
    for j in new_jobs[: int(cfg.get("max_items", 25))]:
        lines.append(f"- {j['title']} @ {j['company']} | {j['location'] or 'ubicación no indicada'}")
        lines.append(f"  {j['url']}")
    for p in changed:
        lines.append(f"- CAMBIÓ la página de empleo de {p['name']}: {p['url']}")
    if errors:
        lines += ["", "FUENTES CON ERROR (informativo): " + "; ".join(errors)]
    print("\n".join(lines))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        log(f"ERROR FATAL {e!r}")
        print(f"asist_jobs.py falló: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(1)

# ── latido (añadido 2026-11-03): prueba de que este job corrió y terminó ──
try:
    import pathlib as _pl
    import sys as _sys
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
    import hb as _hb
    _hb.mark("asist_jobs")
except Exception:  # un fallo del latido nunca debe tumbar el job
    pass
