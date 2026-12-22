#!/usr/bin/env python3
"""QR con icono macizo dentro de la tinta + verificación a cuatro tamaños.

Uso:
    python qr_icono_macizo.py <url> <salida.png> [tono]

Deja <salida.png> (tarjeta editorial) y <salida>-solo.png (QR suelto), y comprueba
ambos con zxing-cpp y OpenCV al 100 %, 50 %, 33 % y 25 %.
Requiere: segno, pillow, opencv-python-headless, zxing-cpp.
"""
import sys

import cv2
import segno
import zxingcpp
from PIL import Image, ImageDraw, ImageFont

PAPEL = "#F6F3EC"
BASE = "#7A2E1A"      # módulos: teja oscuro, 8,5:1 sobre papel
TEJA = "#A8442A"      # acento: filetes y etiquetas
TINTA = "#1A1714"
SUAVE = "#6B5E56"

CELL, BORDER = 26, 4
RADIO_ICONO = 4.2     # en celdas; por encima de 4,5 come datos
TRAZO = 0.26          # grosor del trazo del icono, en celdas

FONTS = {
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "monob": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
}


def fuente(clave, tam):
    return ImageFont.truetype(FONTS[clave], tam)


def con_tracking(d, xy, texto, fnt, color, tr=0.0):
    x, y = xy
    for ch in texto:
        d.text((x, y), ch, font=fnt, fill=color)
        x += d.textlength(ch, font=fnt) + tr


def qr_con_icono(url, tono):
    qr = segno.make(url, error="h")
    matriz = [list(f) for f in qr.matrix]
    n = len(matriz)
    lado = (n + 2 * BORDER) * CELL
    quiet = BORDER * CELL

    img = Image.new("RGB", (lado, lado), PAPEL)
    d = ImageDraw.Draw(img)
    for y in range(n):
        for x in range(n):
            if matriz[y][x]:
                px, py = quiet + x * CELL, quiet + y * CELL
                # módulo entero y contiguo: sin aire entre módulos
                d.rectangle([px, py, px + CELL - 1, py + CELL - 1], fill=BASE)

    # icono macizo: rellena, no aclara; el centro del módulo sigue oscuro
    cx = quiet + (n // 2) * CELL + CELL // 2
    cy = quiet + (n // 2) * CELL + CELL // 2
    r = int(CELL * RADIO_ICONO)
    w = max(6, int(CELL * TRAZO))
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=tono)
    d.rectangle([cx - r, cy, cx + r, cy + int(r * 0.55)], fill=tono)
    d.line([cx - int(r * 0.55), cy - int(r * 0.80), cx - int(r * 0.95), cy - int(r * 1.15)], fill=tono, width=w)
    d.line([cx + int(r * 0.55), cy - int(r * 0.80), cx + int(r * 0.95), cy - int(r * 1.15)], fill=tono, width=w)
    er = int(r * 0.20)
    for signo in (-1, 1):
        ex = cx + signo * int(r * 0.55)
        ey = cy - int(r * 0.30)
        d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=BASE)
    return img


def tarjeta(solo, url):
    lado = solo.width
    margen, pad, barra = 90, 26, 32
    w = lado + 2 * margen
    h = 150 + barra + lado + 2 * pad + 300
    img = Image.new("RGB", (w, h), PAPEL)
    d = ImageDraw.Draw(img)

    con_tracking(d, (margen, 66), "JORGE VALDES", fuente("monob", 26), TINTA, 3.2)
    et = "ANDROID ENGINEER"
    ancho = sum(d.textlength(c, font=fuente("mono", 17)) + 3 for c in et)
    con_tracking(d, (w - margen - ancho, 74), et, fuente("mono", 17), SUAVE, 3)
    d.line([(margen, 112), (w - margen, 112)], fill=TINTA, width=2)

    wx0, wy0 = margen, 140
    wx1, wy1 = w - margen, 140 + barra + lado + 2 * pad
    d.rectangle([wx0, wy0, wx1, wy1], outline=TINTA, width=2)
    d.line([(wx0, wy0 + barra), (wx1, wy0 + barra)], fill=TINTA, width=2)
    for i, color in enumerate([TEJA, SUAVE, SUAVE]):
        cx = wx0 + 20 + i * 20
        d.ellipse([cx, wy0 + 11, cx + 9, wy0 + 20], fill=color)
    d.text((wx0 + 92, wy0 + 7), "~/portfolio", font=fuente("mono", 17), fill=SUAVE)
    img.paste(solo, (wx0 + pad, wy0 + barra + pad))

    fy = wy1 + 60
    d.text((margen, fy), "Kotlin · Compose · Clean Architecture", font=fuente("serif", 34), fill=TINTA)
    d.line([(margen, fy + 60), (margen + 120, fy + 60)], fill=TEJA, width=4)
    con_tracking(d, (margen, fy + 82), url.replace("https://", "").upper(), fuente("mono", 16), SUAVE, 2.4)
    d.line([(margen, h - 62), (w - margen, h - 62)], fill=SUAVE, width=1)
    con_tracking(d, (margen, h - 48), "KENDALL, MIAMI", fuente("mono", 14), SUAVE, 2.6)
    return img


def comprobar(ruta, url, etiqueta):
    zx = zxingcpp.read_barcode(Image.open(ruta))
    ok_zx = bool(zx and zx.text == url)
    ok_cv = cv2.QRCodeDetector().detectAndDecode(cv2.imread(ruta))[0] == url
    print(f"{etiqueta:<16} zxing={'OK' if ok_zx else 'NO':<3} opencv={'OK' if ok_cv else 'NO'}")
    return ok_zx and ok_cv


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    url, salida = sys.argv[1], sys.argv[2]
    tono = sys.argv[3] if len(sys.argv) > 3 else "#C08560"

    solo = qr_con_icono(url, tono)
    solo_path = salida.replace(".png", "-solo.png")
    solo.save(solo_path)
    img = tarjeta(solo, url)
    img.save(salida)

    todo = comprobar(salida, url, "tarjeta")
    todo &= comprobar(solo_path, url, "solo QR")
    for div, et in ((2, "50%"), (3, "33%"), (4, "25%")):
        p = f"/tmp/qr_check_{div}.png"
        img.resize((img.width // div, img.height // div), Image.LANCZOS).save(p)
        todo &= comprobar(p, url, f"tarjeta {et}")

    print("\nENTREGABLE" if todo else "\nNO ENTREGAR: no lee en algún tamaño")
    return 0 if todo else 2


if __name__ == "__main__":
    sys.exit(main())
