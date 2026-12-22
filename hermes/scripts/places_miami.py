import json, os, time, urllib.request, pathlib, re

KEY = None
for line in (pathlib.Path.home() / ".hermes/.env").read_text().splitlines():
    if line.startswith("GOOGLE_MAPS_API_KEY="):
        KEY = line.split("=", 1)[1].strip()

ZONAS = ["Brickell Miami", "Downtown Miami", "Miami Beach", "Doral FL", "Coral Gables FL",
         "Wynwood Miami", "Aventura FL", "Kendall Miami", "Sunny Isles Beach FL", "Miami Design District"]
TERMINOS = ["mobile app development company", "software development company",
            "flutter app development company", "android app development company"]

def buscar(q):
    body = json.dumps({"textQuery": q, "maxResultCount": 20, "languageCode": "en"}).encode()
    req = urllib.request.Request(
        "https://places.googleapis.com/v1/places:searchText", data=body,
        headers={"Content-Type": "application/json", "X-Goog-Api-Key": KEY,
                 "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.websiteUri,places.internationalPhoneNumber,places.primaryTypeDisplayName"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r).get("places", [])
    except Exception as e:
        print("  ERR", q, str(e)[:80])
        return []

vistos, filas = {}, []
for z in ZONAS:
    for t in TERMINOS:
        q = f"{t} in {z}"
        for p in buscar(q):
            web = p.get("websiteUri") or ""
            dom = re.sub(r"^https?://(www\.)?", "", web).split("/")[0].lower() if web else ""
            clave = dom or p.get("displayName", {}).get("text", "").lower()
            if clave in vistos:
                vistos[clave]["zonas"].add(z)
                continue
            fila = {"nombre": p.get("displayName", {}).get("text", ""), "web": web, "dominio": dom,
                    "direccion": p.get("formattedAddress", ""), "telefono": p.get("internationalPhoneNumber", ""),
                    "tipo": (p.get("primaryTypeDisplayName") or {}).get("text", ""), "zonas": {z}}
            vistos[clave] = fila
            filas.append(fila)
        time.sleep(0.4)

for f in filas:
    f["zonas"] = sorted(f["zonas"])

out = pathlib.Path.home() / ".hermes/job-search/data/places-miami.json"
out.write_text(json.dumps(filas, ensure_ascii=False, indent=1))
print(f"empresas únicas: {len(filas)} → {out}")
con_web = [f for f in filas if f["dominio"]]
print("con web:", len(con_web))
for f in con_web[:15]:
    print(" -", f["nombre"][:55], "|", f["dominio"])
