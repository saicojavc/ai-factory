"""Utilidades para retocar capturas: tapar texto y reescribirlo en el mismo sitio.

Requiere Pillow. Noto Sans está en /usr/share/fonts/truetype/noto/ (Roboto no suele estar).
"""
from PIL import Image, ImageDraw, ImageFont

R = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
_cache = {}


def font(size, bold=False):
    k = (size, bold)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(B if bold else R, size)
    return _cache[k]


def ancho(texto, size, bold=False):
    bb = font(size, bold).getbbox(texto)
    return bb[2] - bb[0]


def size_por_ancho(texto, objetivo, bold=False):
    """Tamaño cuyo ancho se acerca al del texto original (mejor que igualar la altura de la banda)."""
    mejor, dif = 12, 1e9
    for s in range(9, 70):
        d = abs(ancho(texto, s, bold) - objetivo)
        if d < dif:
            dif, mejor = d, s
    return mejor


def tapar(im, box, gap=3):
    """Interpola por columna entre la fila de arriba y la de abajo. Solo con fondo liso alrededor."""
    x0, y0, x1, y1 = box
    px = im.load()
    w, h = im.size
    yt, yb = max(0, y0 - gap), min(h - 1, y1 + gap)
    n = max(1, yb - yt)
    for x in range(x0, x1 + 1):
        ct, cb = px[x, yt], px[x, yb]
        for y in range(y0, y1 + 1):
            t = (y - yt) / n
            px[x, y] = tuple(int(round(ct[i] + (cb[i] - ct[i]) * t)) for i in range(3))


def tapar_fila(im, box, xref):
    """Rellena fila a fila con el color de (xref, y). xref debe caer en fondo limpio del MISMO elemento."""
    x0, y0, x1, y1 = box
    px = im.load()
    for y in range(y0, y1 + 1):
        col = px[xref, y]
        for x in range(x0, x1 + 1):
            px[x, y] = col


def borra(im, ink, pad=6, gap=5):
    """Borra la caja de tinta ink=(x0,y0,x1,y1) con margen, muestreando fuera del texto."""
    x0, y0, x1, y1 = ink
    tapar(im, (x0 - pad, y0 - pad, x1 + pad, y1 + pad), gap=gap)


def escribe(im, xy, texto, size, color, bold=False, anchor="la"):
    ImageDraw.Draw(im).text(xy, texto, font=font(size, bold), fill=color, anchor=anchor)


def reemplaza(im, box, texto, color, bold=False, x=None, y_centro=None, size=None):
    """Tapa el box y escribe el texto nuevo; si no se da size, se ajusta al ancho del box."""
    x0, y0, x1, y1 = box
    s = size or size_por_ancho(texto, x1 - x0, bold)
    tapar(im, box)
    yc = (y0 + y1) // 2 if y_centro is None else y_centro
    escribe(im, (x0 if x is None else x, yc), texto, s, color, bold, anchor="lm")
    return s
