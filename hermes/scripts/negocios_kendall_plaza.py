import json, pathlib, urllib.request, urllib.parse, time

KEY = None
for l in (pathlib.Path.home() / ".hermes/.env").read_text().splitlines():
    if l.startswith("GOOGLE_MAPS_API_KEY="):
        KEY = l.split("=", 1)[1].strip()

def post(url, body, mask):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "X-Goog-Api-Key": KEY, "X-Goog-FieldMask": mask})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

# 1. coordenadas del edificio
res = post("https://places.googleapis.com/v1/places:searchText",
           {"textQuery": "10661 N Kendall Dr Ste 218, Miami, FL 33176", "maxResultCount": 1},
           "places.displayName,places.formattedAddress,places.location")
p = res["places"][0]
lat, lng = p["location"]["latitude"], p["location"]["longitude"]
print("BASE:", p["displayName"]["text"], "|", p["formattedAddress"])
print(f"coords: {lat:.6f},{lng:.6f}\n")

# 2. negocios de oficina en 250 m
tipos = ["accounting", "insurance_agency", "lawyer", "real_estate_agency", "bank",
         "doctor", "dentist", "finance", "travel_agency", "local_government_office"]
vistos = {}
for t in tipos:
    try:
        r = post("https://places.googleapis.com/v1/places:searchNearby",
                 {"includedTypes": [t], "maxResultCount": 20,
                  "locationRestriction": {"circle": {"center": {"latitude": lat, "longitude": lng}, "radius": 300}}},
                 "places.displayName,places.formattedAddress,places.nationalPhoneNumber,places.websiteUri,places.primaryTypeDisplayName,places.types,places.rating,places.userRatingCount")
    except Exception as e:
        print("err", t, e); continue
    for q in r.get("places", []):
        nombre = q["displayName"]["text"]
        if nombre in vistos:
            continue
        vistos[nombre] = {
            "tipo": (q.get("primaryTypeDisplayName") or {}).get("text", t),
            "dir": q.get("formattedAddress", ""),
            "tel": q.get("nationalPhoneNumber", ""),
            "web": q.get("websiteUri", ""),
            "rating": q.get("rating"), "n": q.get("userRatingCount"),
        }
    time.sleep(0.2)

print(f"negocios únicos: {len(vistos)}\n")
for n, d in sorted(vistos.items(), key=lambda x: x[1]["dir"]):
    print(f"- {n} | {d['tipo']} | {d['dir'][:52]} | {d['tel']} | {d['web'][:45]} | {d['rating']}({d['n']})")
