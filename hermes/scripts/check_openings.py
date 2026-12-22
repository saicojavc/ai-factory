import re, json, urllib.request, ssl, concurrent.futures as cf

ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"}
KW = ("android","kotlin","flutter","mobile","ios developer","react native","frontend","front-end","web developer","full stack","fullstack")

EMPRESAS = {
 "Reef Technology":"https://reeftechnology.com/careers/",
 "Kaseya":"https://www.kaseya.com/careers/",
 "ShipMonk":"https://www.shipmonk.com/careers",
 "Taxfyle":"https://taxfyle.applytojob.com/",
 "UKG":"https://www.ukg.com/careers",
 "Brightline":"https://www.gobrightline.com/careers",
 "Novo":"https://novo.co/careers",
 "Yuga Labs":"https://www.yuga.com/careers",
 "TelevisaUnivision":"https://corporate.televisaunivision.com/careers/",
 "Virgin Voyages":"https://www.virginvoyages.com/careers",
 "MoonPay":"https://www.moonpay.com/careers",
 "Bolder Apps":"https://www.bolderapps.com/careers",
 "Appluex":"https://appluex.com/careers",
 "Kubikware":"https://secondbrain.kubikware.com/",
 "TECKpert":"https://teckpert.com/careers/",
 "GVM":"https://gvmtechnologies.com/career/",
 "Marotino":"https://marotino.com/careers",
 "Cenango":"https://cenango.com/cenango-careers/",
 "26 Lines of Code":"https://26loc.com/jobs/",
 "Revelo":"https://www.revelo.com/careers",
}

def traer(u, t=15):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t, context=ctx) as r:
            return r.status, r.read(600000).decode("utf-8","ignore"), r.geturl()
    except Exception as e:
        return getattr(e,'code',0), "", ""

def analizar(item):
    nombre, url = item
    st, html, final = traer(url)
    if not html:
        return nombre, st, "sin acceso", [], ""
    low = html.lower()
    ats = ""
    for pat, tag in ((r"boards\.greenhouse\.io/([a-z0-9\-]+)", "gh"), (r"jobs\.lever\.co/([a-z0-9\-]+)", "lever"),
                     (r"jobs\.ashbyhq\.com/([a-z0-9\-]+)", "ashby"), (r"workday", "workday"),
                     (r"myworkdayjobs\.com/([a-z0-9\-]+)", "workday")):
        m = re.search(pat, low)
        if m:
            ats = tag + (":" + m.group(1) if m.groups() else "")
            break
    # títulos de puestos en la página
    titulos = re.findall(r'<h[23][^>]*>\s*(?:<a[^>]*>)?\s*([A-Z][^<>{}]{4,70})\s*', html)
    hits = [t.strip() for t in titulos if any(k in t.lower() for k in KW)]
    return nombre, st, ats or "—", hits[:6], final

print(f"{'EMPRESA':<20} {'HTTP':<5} {'ATS':<28} PUESTOS MÓVIL/WEB EN LA PÁGINA")
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    for nombre, st, ats, hits, final in ex.map(analizar, EMPRESAS.items()):
        print(f"{nombre:<20} {str(st):<5} {ats[:28]:<28} {', '.join(hits)[:70] if hits else 'ninguno visible'}")
