import json, pathlib, urllib.request, urllib.parse, time

KEY = None
for line in (pathlib.Path.home() / ".hermes/.env").read_text().splitlines():
    if line.startswith("GOOGLE_MAPS_API_KEY="):
        KEY = line.split("=", 1)[1].strip()

def buscar(q):
    body = json.dumps({"textQuery": q, "maxResultCount": 2, "languageCode": "es"}).encode()
    req = urllib.request.Request("https://places.googleapis.com/v1/places:searchText", data=body,
        headers={"Content-Type": "application/json", "X-Goog-Api-Key": KEY,
                 "X-Goog-FieldMask": "places.displayName,places.formattedAddress"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.load(r).get("places", [])
    except Exception:
        return []

CONSULTAS = [
 "Dentistry of Miami 7800 SW 87th Ave",
 "Bomnin Chevrolet West Kendall",
 "Bean Automotive Group Miami Kendall",
 "Towers of Kendale Lakes Condominium",
 "Diverse Home Care Services Kendall Miami",
 "FirstService Residential Miami",
 "South Kendall Animal Hospital",
 "Woof Gang Bakery Grooming Kendall",
 "Massage Envy Kendall Miami",
 "Dental Associates of Kendall",
 "PrideStaff Doral",
 "Surgery Partners Miami",
]
for q in CONSULTAS:
    ps = buscar(q)
    if ps:
        p = ps[0]
        addr = p.get("formattedAddress", "")
        link = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(addr)
        print(f"{q[:38]:<38} | {addr[:62]:<62} | {link}")
    else:
        print(f"{q[:38]:<38} | (sin resultado)")
    time.sleep(0.3)
