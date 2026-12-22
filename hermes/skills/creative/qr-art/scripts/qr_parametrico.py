#!/usr/bin/env python3
"""QR paramétrico editorial: segno + Pillow, módulos contiguos, verificado con zxing.

Uso: editar URL y NOMBRE arriba y ejecutar. Deja el PNG en ~/Documents y comprueba el
código al tamaño original y al 33 % (simulación de tarjeta impresa).
"""
import cv2
import segno
import zxingcpp
from PIL import Image, ImageDraw, ImageFont

# ---------------- a editar ----------------
URL = "https://jorge-android-dev.web.app"
NOMBRE = "Jorge Valdés"
STACK = "KOTLIN · COMPOSE · CLEAN ARCHITECTURE"
SALIDA = "/home/jorge/Documents/qr-portfolio.png"
# ------------------------------------------

PAPEL, MODULOS, ACENTO, TINTA, SUAVE = "#F6F3EC", "#7A2E1A", "#A8442A", "#1A1714", "#6B5E56"
CELL, BORDER, MARGIN = 22, 4, 96

F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F_MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def spaced(draw, xy, text, fnt, fill, tracking=0.0):
    """Mono en mayúsculas con letter-spacing (Pillow no lo trae)."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking


def main():
    qr = segno.make(URL, error="h")
    matrix, n = qr.matrix, len(qr.matrix)
    lado_qr = (n + 2 * BORDER) * CELL          # exacto: sin división con resto
    quiet = BORDER * CELL

    ancho = lado_qr + 2 * MARGIN
    alto = lado_qr + 2 * MARGIN + 200
    img = Image.new("RGB", (ancho, alto), PAPEL)
    d = ImageDraw.Draw(img)

    spaced(d, (MARGIN, 54), "PORTFOLIO · ANDROID", font(F_MONO, 15), SUAVE, 3)
    d.line([(MARGIN, 92), (ancho - MARGIN, 92)], fill=ACENTO, width=3)

    qx, qy = MARGIN, 128
    for my in range(n):
        for mx in range(n):
            if matrix[my][mx]:                  # contiguo: celda completa, sin aire
                px, py = qx + quiet + mx * CELL, qy + quiet + my * CELL
                d.rectangle([px, py, px + CELL - 1, py + CELL - 1], fill=MODULOS)  # Pillow: coords inclusivas

    fy = qy + lado_qr + 34
    d.text((MARGIN, fy), NOMBRE, font=font(F_SERIF, 40), fill=TINTA)
    spaced(d, (MARGIN, fy + 58), STACK, font(F_MONO, 13), SUAVE, 2)
    spaced(d, (MARGIN, fy + 84), URL.replace("https://", "").upper(), font(F_MONOB, 13), ACENTO, 2)

    img.save(SALIDA)

    ok_cv = cv2.QRCodeDetector().detectAndDecode(cv2.imread(SALIDA))[0] == URL
    r = zxingcpp.read_barcode(Image.open(SALIDA))
    print(f"{ancho}x{alto}")
    print(f"OpenCV   : {'OK' if ok_cv else 'FALLA'}")
    print(f"ZXing    : {'OK' if r and r.text == URL else 'FALLA'}")

    # a tamaño de uso: 50 % (tarjeta), 33 % (sello), 25 % (visita impresa)
    for div in (2, 3, 4):
        p = f"/tmp/qr_check_{div}.png"
        img.resize((ancho // div, alto // div), Image.LANCZOS).save(p)
        rr = zxingcpp.read_barcode(Image.open(p))
        print(f"ZXing {100 // div}%: {'OK' if rr and rr.text == URL else 'FALLA'}")


if __name__ == "__main__":
    main()
