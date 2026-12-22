"""Recorta una zona de una captura y le pinta una rejilla con coordenadas para medir.

Uso: python3 rejilla.py captura.jpg x0 y0 x1 y1 escala salida.png
Ojo: leer las etiquetas con cuidado; a ojo se desvía y el texto viejo asoma por el borde.
"""
import sys
from PIL import Image, ImageDraw

src = sys.argv[1]
x0, y0, x1, y1 = map(int, sys.argv[2:6])
esc = float(sys.argv[6])
dst = sys.argv[7]

im = Image.open(src).convert("RGB").crop((x0, y0, x1, y1))
w, h = im.size
im = im.resize((int(w * esc), int(h * esc)), Image.LANCZOS)
d = ImageDraw.Draw(im)

for gx in range(0, w + 1, 25):
    X = gx * esc
    d.line([(X, 0), (X, im.size[1])], fill=(255, 0, 128), width=1)
    if gx % 50 == 0:
        d.text((X + 2, 2), str(x0 + gx), fill=(255, 0, 128))
for gy in range(0, h + 1, 25):
    Y = gy * esc
    d.line([(0, Y), (im.size[0], Y)], fill=(255, 0, 128), width=1)
    if gy % 50 == 0:
        d.text((2, Y + 1), str(y0 + gy), fill=(255, 0, 128))

im.save(dst)
print(dst, im.size)
