import json, pathlib, urllib.request, urllib.parse, time

KEY = None
for line in (pathlib.Path.home() / ".hermes/.env").read_text().splitlines():
    if line.startswith("GOOGLE_MAPS_API_KEY="):
        KEY = line.split("=", 1)[1].strip()

def places(q):
    body = json.dumps({"textQuery": q, "maxResultCount": 3, "languageCode": "en"}).encode()
    req = urllib.request.Request("https://places.googleapis.com/v1/places:searchText", data=body,
        headers={"Content-Type": "application/json", "X-Goog-Api-Key": KEY,
                 "X-Goog-FieldMask": "places.displayName,places.formattedAddress"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.load(r).get("places", [])
    except Exception:
        return []

def link(addr):
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(addr)

PRODUCTO = ["Reef Technology Miami", "Kaseya Miami", "ShipMonk Fort Lauderdale", "Taxfyle Miami",
            "UKG Weston Florida", "Brightline Miami", "Novo Miami", "MoonPay Miami",
            "Yuga Labs Miami", "TelevisaUnivision Miami", "Virgin Voyages Miami"]

print("### B. Empresas de producto\n")
for nombre in PRODUCTO:
    ps = places(nombre)
    if ps:
        p = ps[0]
        addr = p.get("formattedAddress", "")
        print(f"- **{nombre.split(' Miami')[0]}** — {addr}")
        print(f"  {link(addr)}")
    else:
        print(f"- **{nombre}** — sin resultado en Maps")
    time.sleep(0.3)

ESTUDIOS = {
 "Bolder Apps": "78 SW 7th Ave, Miami, FL 33130",
 "Appluex": "995 SW 84th Ave, Miami, FL 33144",
 "Kubikware": "2980 NE 207th St Ste 300, Aventura, FL 33180",
 "TECKpert": "14707 S Dixie Hwy Ste 214, Palmetto Bay, FL 33176",
 "GVM Technologies": "333 SE 2nd Ave Ste 2000, Miami, FL 33131",
 "Marotino": "66 W Flagler St, Miami, FL 33130",
 "Cenango": "66 W Flagler St Ste 900, Miami, FL 33130",
 "26 Lines of Code": "6917 Collins Ave, Miami Beach, FL 33141",
 "SDSol Technologies": "1200 Brickell Ave Ste 1260, Miami, FL 33131",
 "Revelo": "6 W Flagler St, Miami, FL 33130",
 "Netfluence": "1395 Brickell Ave, Miami, FL 33131",
 "LowCode Agency": "601 Brickell Key Dr #700, Miami, FL 33131",
}
print("\n### C. Estudios\n")
for n, a in ESTUDIOS.items():
    print(f"- **{n}** — {a}")
    print(f"  {link(a)}")
