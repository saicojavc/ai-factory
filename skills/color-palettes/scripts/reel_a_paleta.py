#!/usr/bin/env python3
"""De un reel a una hoja de contactos y, si hace falta, a hex muestreados.

Dos modos, que se usan seguidos:

  1) hoja de contactos, en una sola imagen, para entender la estructura del video
     (cuantas paletas, en que orden, donde estan los bloques de color):

       python3 reel_a_paleta.py reel.mp4 --hoja /tmp/hoja.png

  2) muestreo de color de una zona concreta, descartando el fondo por tono:

       python3 reel_a_paleta.py reel.mp4 --muestra "0.60,0.09,0.99,0.20" --fondo 0.65-0.87 --t 6

El muestreo es el ULTIMO recurso: si en el video se leen los codigos, mandan los codigos.
La compresion mueve los valores 1-3 puntos, asi que lo muestreado se entrega como aproximado.

Requiere ffmpeg en el PATH y Pillow (el venv de yt-dlp sirve si ya tiene pillow).
"""

import subprocess
import sys
import colorsys
from collections import Counter


def _args(argv):
    op = {"hoja": None, "fps": 0.6, "rejilla": "5x3", "muestra": None, "fondo": None, "colores": 5, "t": 0.0}
    i = 1
    while i < len(argv):
        if argv[i].startswith("--"):
            k = argv[i][2:]
            v = argv[i + 1] if i + 1 < len(argv) else None
            if k in ("rejilla", "muestra"):
                op[k] = v
            elif k in ("fps", "colores", "t"):
                op[k] = float(v)
            elif k in ("hoja", "fondo"):
                op[k] = v
            i += 2
        else:
            op["video"] = argv[i]
            i += 1
    return op


def hoja(video, destino, fps, rejilla):
    cols, filas = (int(x) for x in rejilla.lower().split("x"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video,
                    "-vf", f"fps={fps},scale=360:-1,tile={cols}x{filas}",
                    "-frames:v", "1", destino], check=True)
    print(destino)


def muestrear(video, caja, fondo, colores, segundo=0.0):
    """caja = 'x0,y0,x1,y1' en fracciones 0-1 del fotograma."""
    from PIL import Image
    tmp = "/tmp/_reel_muestra.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(segundo), "-i", video,
                    "-frames:v", "1", tmp], check=True)
    im = Image.open(tmp).convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = (float(v) for v in caja.split(","))
    recorte = im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))

    hmin, hmax = (float(v) for v in fondo.split("-")) if fondo else (None, None)

    def es_fondo(r, g, b):
        hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if hmin is not None and hmin <= hh <= hmax and s > 0.22:
            return True
        return v < 0.08  # negro de la interfaz / barras

    px = [p for p in recorte.getdata() if not es_fondo(*p)]
    total = max(1, len(px))
    cuant = Counter((r // 8 * 8, g // 8 * 8, b // 8 * 8) for r, g, b in px)

    print(f"# zona {caja} · {len(px)} px utiles de {recorte.width * recorte.height}")
    for (r, g, b), n in cuant.most_common(int(colores)):
        if n / total < 0.02:
            continue
        hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        print(f"#{r:02X}{g:02X}{b:02X}  {100 * n / total:4.1f}%  H {hh * 360:5.1f}  S {s:.2f}  V {v:.2f}")


if __name__ == "__main__":
    o = _args(sys.argv)
    if "video" not in o:
        print(__doc__)
        raise SystemExit(2)
    if o["hoja"]:
        hoja(o["video"], o["hoja"], o["fps"], o["rejilla"])
    if o["muestra"]:
        muestrear(o["video"], o["muestra"], o["fondo"], o["colores"], o["t"])
    if not o["hoja"] and not o["muestra"]:
        print(__doc__)
