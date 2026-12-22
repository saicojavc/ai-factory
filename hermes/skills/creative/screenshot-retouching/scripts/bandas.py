"""Detección de líneas de texto en capturas: bandas de filas con píxeles claros.

Sin numpy a propósito: el python de Hermes no lo trae y 591x1280 se recorre en menos de 1 s.
Uso: python3 bandas.py captura.jpg [otra.jpg ...]
"""
import sys
from PIL import Image


def bandas(path, umbral=110, min_px=4, min_alto=6):
    im = Image.open(path).convert("RGB")
    g = im.convert("L")
    w, h = g.size
    px = g.load()
    filas = [sum(1 for x in range(w) if px[x, y] > umbral) for y in range(h)]
    activo = [c > min_px for c in filas]
    out, ini = [], None
    for y, visto in enumerate(activo):
        if visto and ini is None:
            ini = y
        elif not visto and ini is not None:
            if y - ini >= min_alto:
                out.append((ini, y - 1))
            ini = None
    if ini is not None:
        out.append((ini, h - 1))
    res = []
    for y0, y1 in out:
        x0, x1 = w, -1
        for y in range(y0, y1 + 1):
            for x in range(w):
                if px[x, y] > umbral:
                    x0, x1 = min(x0, x), max(x1, x)
        res.append(dict(y0=y0, y1=y1, x0=x0, x1=x1, alto=y1 - y0 + 1))
    return im, res


if __name__ == "__main__":
    for p in sys.argv[1:]:
        im, r = bandas(p)
        print("==", p.split("/")[-1], im.size)
        for b in r:
            print(f"   y {b['y0']:4}-{b['y1']:4} (h{b['alto']:3})  x {b['x0']:3}-{b['x1']:3}")
