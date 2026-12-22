import urllib.request, ssl, concurrent.futures as cf
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0"}
URLS = {
 "Reef Technology":"https://reeftechnology.com/careers/",
 "Papa":"https://www.papa.com/careers",
 "Kaseya":"https://www.kaseya.com/careers/",
 "Taxfyle":"https://taxfyle.applytojob.com/",
 "ShipMonk":"https://www.shipmonk.com/careers",
 "UKG":"https://www.ukg.com/careers",
 "Magic Leap":"https://www.magicleap.com/en-us/careers",
 "Chewy":"https://www.chewy.com/app/content/careers",
 "TelevisaUnivision":"https://corporate.televisaunivision.com/careers/",
 "Telemundo":"https://www.nbcunicareers.com/",
 "Royal Caribbean":"https://www.royalcaribbeangroup.com/careers/",
 "Carnival":"https://www.carnivalcorp.com/careers",
 "Norwegian":"https://www.nclhltd.com/careers",
 "Virgin Voyages":"https://www.virginvoyages.com/careers",
 "Brightline":"https://www.gobrightline.com/careers",
 "Ryder":"https://www.ryder.com/en-us/careers",
 "AutoNation":"https://www.autonation.com/careers",
 "Lennar":"https://www.lennar.com/careers",
 "ADT":"https://www.adt.com/careers",
 "MoonPay":"https://www.moonpay.com/careers",
 "Yuga Labs":"https://www.yuga.com/careers",
 "OpenStore":"https://openstore.com/careers",
 "Novo":"https://novo.co/careers",
 "Bolder Apps":"https://www.bolderapps.com/careers",
 "SDSol":"https://www.sdsol.com/careers/",
 "TECKpert":"https://teckpert.com/careers/",
 "Kubikware":"https://kubikware.com/",
 "LowCode Agency":"https://www.lowcode.agency/careers",
 "Netfluence":"https://netfluencecorp.com/",
 "Revelo":"https://www.revelo.com/careers",
}
def chk(item):
    n,u=item
    try:
        req=urllib.request.Request(u,headers=UA)
        with urllib.request.urlopen(req,timeout=12,context=ctx) as r:
            return n,u,r.status,r.geturl()
    except Exception as e:
        return n,u,getattr(e,'code',0) or 'ERR',''
with cf.ThreadPoolExecutor(max_workers=12) as ex:
    for n,u,s,f in ex.map(chk, URLS.items()):
        print(f"{str(s):<4} {n:<20} {u[:58]}")
