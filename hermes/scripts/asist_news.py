#!/usr/bin/env python3
"""Recolector de noticias (solo librería estándar).

Lee ~/asistente/config/sources.json, descarga los feeds RSS/Atom, descarta lo ya
enviado y lo viejo, y escribe en stdout una lista compacta de ítems NUEVOS.

Pensado como script previo de un cron de Hermes en modo agente: Hermes inyecta
este stdout en el prompt y el modelo selecciona/resume. Si no hay nada nuevo,
imprime {"wakeAgent": false} como última línea para que no se gaste ningún token.
"""
import concurrent.futures as cf
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape

HOME = os.path.expanduser(os.environ.get("ASIST_HOME", "~/asistente"))
CONF = os.environ.get("ASIST_NEWS_CONFIG", f"{HOME}/config/sources.json")
STATE = f"{HOME}/data/news_seen.json"
LOG = f"{HOME}/logs/news.log"
UA = "Mozilla/5.0 (X11; Linux x86_64) asistente-hermes/1.0"


def log(msg):
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now().isoformat(timespec='seconds')} {msg}\n")
    except OSError:
        pass


def strip_html(s, limit=240):
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = re.sub(r"\s+", " ", unescape(s)).strip()
    return s[:limit]


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = parsedate_to_datetime(s)  # RSS (RFC 822)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(s.replace("Z", "+00:00"))  # Atom (ISO 8601)
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d


def local(tag):
    return tag.rsplit("}", 1)[-1]


def child_text(el, *names):
    for c in el:
        if local(c.tag) in names and (c.text or "").strip():
            return c.text.strip()
    return ""


def parse_feed(xml_bytes):
    root = ET.fromstring(xml_bytes)
    items = []
    for el in root.iter():
        kind = local(el.tag)
        if kind not in ("item", "entry"):
            continue
        title = strip_html(child_text(el, "title"), 200)
        link = child_text(el, "link")
        if not link:  # Atom: <link href="..."/>
            for c in el:
                if local(c.tag) == "link" and c.get("href"):
                    if c.get("rel") in (None, "alternate"):
                        link = c.get("href")
                        break
        date = parse_date(child_text(el, "pubDate", "published", "updated", "date"))
        summary = strip_html(child_text(el, "description", "summary", "content", "encoded"))
        if title and link:
            items.append({"title": title, "link": link, "date": date, "summary": summary})
    return items


def fetch(src):
    req = urllib.request.Request(src["url"], headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=int(src.get("timeout", 20))) as r:
        data = r.read()
    return src, parse_feed(data)


def matches(text, patterns):
    return any(re.search(p, text, re.I) for p in patterns)


def main():
    cfg = json.load(open(CONF, encoding="utf-8"))
    max_age = timedelta(hours=cfg.get("max_age_hours", 72))
    max_items = int(cfg.get("max_items", 40))
    exclude = cfg.get("exclude_regex", [])
    now = datetime.now(timezone.utc)

    try:
        seen = json.load(open(STATE, encoding="utf-8"))
    except (OSError, ValueError):
        seen = {}

    results, failures = [], []
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch, s): s for s in cfg["sources"] if s.get("enabled", True)}
        for fut in cf.as_completed(futs):
            s = futs[fut]
            try:
                results.append(fut.result())
            except Exception as e:  # noqa: BLE001 - un feed caído no debe tumbar el resto
                failures.append(f"{s['name']}: {type(e).__name__}")
                log(f"FALLO {s['name']} {s['url']} -> {e!r}")

    if "--check" in sys.argv:  # diagnóstico: no toca el estado ni envía nada
        for src, items in sorted(results, key=lambda r: r[0]["name"]):
            print(f"OK     {src['name']}: {len(items)} ítems")
        for f in sorted(failures):
            print(f"ERROR  {f}")
        return
    if not results and failures:  # todo caído: que NO parezca "sin novedades"
        raise RuntimeError("todos los feeds fallaron: " + "; ".join(sorted(failures)))

    new = []
    for src, items in results:
        must = src.get("must_match_regex", [])
        for it in items:
            key = hashlib.sha1(it["link"].encode()).hexdigest()
            if key in seen:
                continue
            if it["date"] and now - it["date"] > max_age:
                seen[key] = int(time.time())  # viejo: no volver a evaluarlo
                continue
            blob = f"{it['title']} {it['summary']}"
            if must and not matches(blob, must):
                seen[key] = int(time.time())
                continue
            if exclude and matches(blob, exclude):
                seen[key] = int(time.time())
                continue
            new.append((src, it, key))

    new.sort(key=lambda t: t[1]["date"] or now, reverse=True)
    new = new[:max_items]

    if not new:
        log(f"sin novedades; fallos={len(failures)}")
        print('{"wakeAgent": false}')
        return

    lines = [f"ÍTEMS NUEVOS ({len(new)}) — {datetime.now().strftime('%Y-%m-%d %H:%M')}", ""]
    for src, it, key in new:
        d = it["date"].astimezone().strftime("%m-%d") if it["date"] else "s/f"
        lines.append(f"[{src.get('topic', 'general')}] {it['title']} ({src['name']}, {d})")
        lines.append(f"  {it['link']}")
        if it["summary"]:
            lines.append(f"  {it['summary']}")
        seen[key] = int(time.time())
    if failures:
        lines += ["", "FEEDS CON ERROR (no es noticia, solo informativo): " + "; ".join(sorted(failures))]
    print("\n".join(lines))

    cutoff = time.time() - 30 * 86400
    seen = {k: v for k, v in seen.items() if v >= cutoff}
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(seen, f)
    os.replace(tmp, STATE)
    log(f"enviados {len(new)} ítems; fallos={len(failures)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        log(f"ERROR FATAL {e!r}")
        print(f"asist_news.py falló: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(1)

# ── latido (añadido 2026-11-03): prueba de que este job corrió y terminó ──
try:
    import pathlib as _pl
    import sys as _sys
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
    import hb as _hb
    _hb.mark("asist_news")
except Exception:  # un fallo del latido nunca debe tumbar el job
    pass
