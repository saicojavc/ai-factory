#!/usr/bin/env python3
"""Evidencia de mercado: cuenta negocios reales de un sector y mide señales de dolor.

No envía nada, no scrapea webs ajenas y no guarda datos personales: solo nombre comercial,
dirección, presencia de web y teléfono público del negocio.

  python3 prospect.py --vertical contractor --city "Kendall, FL" --google --limit 120
  python3 prospect.py --vertical beauty --city "Kendall, FL" --limit 60        # OSM, sin clave

Fuentes:
  - Google Places API (New), Text Search: cobertura real, valoración y reseñas.
    Requiere GOOGLE_MAPS_API_KEY y **cuenta de facturación con tarjeta**.
    SKU que se factura: Text Search Pro — 5.000 peticiones gratis al mes, después 32 $/1.000.
    Una ciudad de 120 negocios son ~8-12 peticiones: cae de sobra en el tramo gratis.
  - OpenStreetMap (Overpass + Nominatim): gratis, sin clave, cobertura parcial → cota inferior.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request

OUT = pathlib.Path.home() / ".hermes/skills/departments/producto/runs"
UA = {"User-Agent": "hermes-producto/1.0 (market evidence, personal use)"}

# etiquetas OSM por vertical
OSM_TAGS = {
    "beauty": ['shop=beauty', 'shop=hairdresser', 'shop=massage', 'leisure=spa', 'shop=nails'],
    "spa": ['leisure=spa', 'shop=massage'],
    "dentist": ['amenity=dentist', 'healthcare=dentist'],
    "restaurant": ['amenity=restaurant', 'amenity=cafe'],
    "lawyer": ['office=lawyer'],
    "contractor": ['craft=builder', 'craft=roofer', 'shop=doityourself'],
    "real_estate": ['office=estate_agent'],
    "auto_repair": ['shop=car_repair'],
    "gym": ['leisure=fitness_centre'],
}

# términos de búsqueda por vertical: en inglés (lo que pone el dueño en su ficha) y en español
GOOGLE_QUERIES = {
    "contractor": ["general contractor", "remodeling contractor", "roofing contractor",
                   "plumber", "handyman", "contratista"],
    "beauty": ["beauty salon", "hair salon", "nail salon", "spa", "salón de belleza"],
    "dentist": ["dentist", "dental clinic", "odontólogo"],
    "restaurant": ["restaurant", "cafe", "bakery"],
    "lawyer": ["lawyer", "attorney", "abogado"],
    "real_estate": ["real estate agency", "real estate agent", "inmobiliaria"],
    "auto_repair": ["auto repair shop", "mechanic", "taller mecánico"],
    "gym": ["gym", "fitness center", "gimnasio"],
    "med_spa": ["med spa", "medical spa", "aesthetic clinic"],
}

CAMPOS = ",".join([
    "places.id", "places.displayName", "places.formattedAddress", "places.websiteUri",
    "places.nationalPhoneNumber", "places.rating", "places.userRatingCount",
    "places.businessStatus", "places.googleMapsUri", "places.primaryTypeDisplayName",
    "places.location", "nextPageToken",
])


def geocode(city: str) -> tuple[float, float, float, float]:
    """Devuelve (oeste, sur, este, norte) de la ciudad."""
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": city, "format": "json", "limit": 1})
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        data = json.load(r)
    if not data:
        raise SystemExit(f"no encontré la ciudad: {city}")
    bb = data[0]["boundingbox"]  # [sur, norte, oeste, este]
    return float(bb[2]), float(bb[0]), float(bb[3]), float(bb[1])


# ---------------------------------------------------------------- OpenStreetMap
def overpass(vertical: str, bbox, limit: int) -> list[dict]:
    tags = OSM_TAGS.get(vertical)
    if not tags:
        raise SystemExit(f"vertical sin etiquetas OSM: {vertical}. Añádela en OSM_TAGS.")
    w, s, e, n = bbox
    parts = "".join(f'node["{t.split("=")[0]}"="{t.split("=")[1]}"]({s},{w},{n},{e});' for t in tags)
    q = f"[out:json][timeout:40];({parts});out tags {limit};"
    els, ok = [], False
    for host in ("https://overpass-api.de/api/interpreter",
                 "https://overpass.kumi.systems/api/interpreter",
                 "https://overpass.private.coffee/api/interpreter"):
        for intento in range(2):
            try:
                req = urllib.request.Request(host, data=urllib.parse.urlencode({"data": q}).encode(),
                                             headers=UA)
                with urllib.request.urlopen(req, timeout=90) as r:
                    els = json.load(r).get("elements", [])
                ok = True
                break
            except Exception:
                time.sleep(3 * (intento + 1))
        if ok:
            break
    if not ok:
        raise SystemExit("ERROR: Overpass no respondió en ningún espejo. No se escribe informe: "
                         "un cero aquí se leería como «no hay negocios» y sería falso.")
    out = []
    for el in els:
        t = el.get("tags") or {}
        out.append({
            "id": f"osm:{el.get('id')}",
            "name": t.get("name") or "",
            "address": " ".join(x for x in (t.get("addr:housenumber"), t.get("addr:street")) if x),
            "website": t.get("website") or t.get("contact:website") or "",
            "phone": t.get("phone") or t.get("contact:phone") or "",
            "rating": None, "reviews": None, "status": "", "maps_url": "",
            "type": "", "lat": el.get("lat"), "lng": el.get("lon"), "source": "osm",
        })
    return [x for x in out if x["name"]]


# ---------------------------------------------------------------- Google Places
def _peticion(url: str, cuerpo: dict, key: str) -> dict:
    req = urllib.request.Request(url, data=json.dumps(cuerpo).encode(), headers={
        "Content-Type": "application/json",
        "X-Goog-Api-Key": key,
        "X-Goog-FieldMask": CAMPOS,
    })
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        crudo = e.read().decode("utf-8", "ignore")
        try:
            detalle = json.loads(crudo)["error"]["message"]
        except Exception:
            detalle = crudo[:300]
        if e.code in (400, 401, 403):
            raise SystemExit(
                "ERROR de la clave de Google: %s\n%s\n\nComprueba que:\n"
                "  1. la clave tiene habilitada «Places API (New)»,\n"
                "  2. el proyecto tiene facturación activa (Google la exige aunque no cobres),\n"
                "  3. la clave permite esta API y no está restringida a otro dominio/IP."
                % (e.code, detalle))
        if e.code == 429:
            raise SystemExit("ERROR: cuota agotada (429). Revisa el consumo en la consola de Google.")
        raise SystemExit(f"ERROR {e.code} de Google Places: {detalle}")
    except urllib.error.URLError as e:
        raise SystemExit(f"ERROR de red al llamar a Google Places: {e.reason}")


def google_places(vertical: str, city: str, limit: int, key: str,
                  max_peticiones: int = 40, bbox=None) -> list[dict]:
    """Text Search con paginación. Devuelve todos los negocios únicos hasta `limit`."""
    terminos = GOOGLE_QUERIES.get(vertical, [vertical])
    url = "https://places.googleapis.com/v1/places:searchText"
    vistos: dict[str, dict] = {}
    peticiones = 0

    for termino in terminos:
        token = None
        while len(vistos) < limit and peticiones < max_peticiones:
            cuerpo = {"textQuery": f"{termino} in {city}", "pageSize": 20, "languageCode": "en"}
            if token:
                cuerpo["pageToken"] = token
            if bbox:
                w, s, e, n = bbox
                cuerpo["locationRestriction"] = {"rectangle": {
                    "low": {"latitude": s, "longitude": w},
                    "high": {"latitude": n, "longitude": e}}}
            data = _peticion(url, cuerpo, key)
            peticiones += 1

            for p in data.get("places", []):
                pid = p.get("id") or p.get("googleMapsUri") or p.get("formattedAddress")
                if not pid or pid in vistos:
                    continue
                vistos[pid] = {
                    "id": pid,
                    "name": (p.get("displayName") or {}).get("text", ""),
                    "address": p.get("formattedAddress", ""),
                    "website": p.get("websiteUri", ""),
                    "phone": p.get("nationalPhoneNumber", ""),
                    "rating": p.get("rating"),
                    "reviews": p.get("userRatingCount"),
                    "status": p.get("businessStatus", ""),
                    "maps_url": p.get("googleMapsUri", ""),
                    "type": (p.get("primaryTypeDisplayName") or {}).get("text", ""),
                    "lat": (p.get("location") or {}).get("latitude"),
                    "lng": (p.get("location") or {}).get("longitude"),
                    "source": "google",
                }
                if len(vistos) >= limit:
                    break

            token = data.get("nextPageToken")
            if not token:
                break
            time.sleep(0.4)  # cortesía con la API

    print(f"  peticiones a Google: {peticiones} · negocios únicos: {len(vistos)}")
    return list(vistos.values())


# ---------------------------------------------------------------- puntuación
def score(b: dict) -> tuple[int, list[str]]:
    pts, why = 0, []
    if b.get("status") == "CLOSED_PERMANENTLY":
        return -1, ["cerrado permanentemente"]
    if not b.get("website"):
        pts += 3
        why.append("sin web en OSM (hay que verificarlo)" if b.get("source") == "osm" else "sin web")
    if b.get("rating") is not None and b["rating"] < 4.0:
        pts += 2
        why.append(f"valoración {b['rating']}")
    if b.get("reviews") is not None and b["reviews"] < 20:
        pts += 2
        why.append(f"{b['reviews']} reseñas")
    if b.get("source") == "osm":
        if not b.get("phone"):
            pts += 1
            why.append("sin teléfono público")
        pts = max(1, pts - 1)          # OSM no tiene reseñas: se descuenta la incertidumbre
    return pts, why


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vertical", required=True, help="contractor, beauty, dentist, restaurant, ...")
    ap.add_argument("--city", required=True)
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--google", action="store_true", help="usar Google Places (requiere clave)")
    ap.add_argument("--max-requests", type=int, default=40,
                    help="tope de peticiones a Google (protege la factura)")
    ap.add_argument("--dry-run", action="store_true", help="enseñar el plan sin llamar a la API")
    a = ap.parse_args()

    key = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()

    if a.dry_run:
        terminos = GOOGLE_QUERIES.get(a.vertical, [a.vertical])
        print(f"Plan: {a.vertical} en {a.city}")
        print(f"  términos: {', '.join(terminos)}")
        print(f"  límite: {a.limit} negocios · tope de peticiones: {a.max_requests}")
        print(f"  clave presente: {'sí' if key else 'NO'}")
        print("  coste esperado: 0 $ si se queda dentro de las 5.000 peticiones gratis al mes.")
        return 0

    if a.google:
        if not key:
            raise SystemExit(
                "Falta GOOGLE_MAPS_API_KEY.\n\n"
                "Google Places (New) exige cuenta de facturación con tarjeta, aunque no cobra\n"
                "dentro del tramo gratis (5.000 peticiones al mes, SKU Text Search Pro).\n\n"
                "  1. console.cloud.google.com → crear proyecto\n"
                "  2. Habilitar «Places API (New)»\n"
                "  3. Facturación → vincular tarjeta\n"
                "  4. Credenciales → crear clave de API → restringirla a «Places API (New)»\n"
                "  5. Añadir a ~/.hermes/.env:  GOOGLE_MAPS_API_KEY=...\n")
        bbox = geocode(a.city)
        negocios = google_places(a.vertical, a.city, a.limit, key, a.max_requests, bbox)
        fuente = "google"
    else:
        negocios, fuente = overpass(a.vertical, geocode(a.city), a.limit), "osm"

    for b in negocios:
        b["score"], b["why"] = score(b)
    negocios.sort(key=lambda b: -b["score"])

    vivos = [b for b in negocios if b.get("status") != "CLOSED_PERMANENTLY"]
    sin_web = sum(1 for b in vivos if not b.get("website"))
    con_rating = [b for b in vivos if b.get("rating") is not None]
    malos = [b for b in con_rating if b["rating"] < 4.0]

    hoy = dt.date.today().isoformat()
    OUT.mkdir(parents=True, exist_ok=True)
    slug = f"{hoy}-prospect-{a.vertical}-{a.city.split(',')[0].lower().replace(' ', '-')}"

    (OUT / f"{slug}.json").write_text(json.dumps(
        {"date": hoy, "vertical": a.vertical, "city": a.city, "source": fuente,
         "total": len(vivos), "sin_web": sin_web, "con_rating": len(con_rating),
         "rating_bajo": len(malos), "businesses": negocios}, ensure_ascii=False, indent=1))

    # CSV para trabajar la lista fuera (hoja de cálculo, correo)
    with open(OUT / f"{slug}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["nombre", "direccion", "telefono", "web", "valoracion", "resenas",
                    "tipo", "estado", "maps", "puntuacion", "motivos"])
        for b in vivos:
            w.writerow([b["name"], b["address"], b["phone"], b["website"], b["rating"],
                        b["reviews"], b.get("type", ""), b.get("status", ""),
                        b.get("maps_url", ""), b["score"], ", ".join(b["why"])])

    lineas = [f"# Evidencia · {a.vertical} en {a.city}", "",
              f"Fuente: {fuente} · {len(vivos)} negocios" +
              (f" ({len(negocios) - len(vivos)} cerrados descartados)" if len(negocios) != len(vivos) else ""),
              ""]
    pct = (100 * sin_web / len(vivos)) if vivos else 0
    if fuente == "osm":
        lineas.append(f"- En OSM **no consta web** para {sin_web} de {len(vivos)} ({pct:.0f} %). "
                      "Eso no prueba que no la tengan: es un dato que falta, no una ausencia. "
                      "Hay que verificarlo uno a uno antes de usarlo como dolor.")
    else:
        lineas.append(f"- **Sin web: {sin_web} de {len(vivos)}** ({pct:.0f} %) — dato de Google Places.")
    if con_rating:
        lineas.append(f"- Con valoración: {len(con_rating)} · por debajo de 4 estrellas: {len(malos)}")
    lineas.append("")
    lineas.append("## Candidatos por señal de dolor")
    for b in vivos[:20]:
        motivo = ", ".join(b["why"]) or "sin señales"
        extra = f" · {b['phone']}" if b.get("phone") else ""
        lineas.append(f"- {b['name']} — {motivo}" + (f" · {b['address']}" if b.get("address") else "") + extra)
    if fuente == "osm":
        lineas += ["", "_OSM no tiene reseñas y su cobertura es parcial: esto es una cota inferior, "
                       "no un censo. Para valoraciones hace falta Google Places._"]

    texto = "\n".join(lineas)
    (OUT / f"{slug}.md").write_text(texto + "\n")
    print(texto)
    print(f"\nGuardado en {OUT / (slug + '.md')} (+ .json y .csv)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
