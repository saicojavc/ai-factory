"""Portada 1600x1000 para la tarjeta de un proyecto del portfolio.

Tres capturas en abanico sobre fondo #0F172A con un halo del color de la app. El mismo
lienzo y las mismas posiciones en todos los proyectos es lo que hace que la sección se lea
como un sistema.

Uso:
    python3 portada.py <dir_capturas> <salida.webp> <acento_hex> <izq> <centro> <der>
    python3 portada.py raw/fitlog out/fitlog.webp 22D3EE 4.webp 0.webp 1.webp

    python3 portada.py --hoja <dir_raiz> hoja.png fitlog ada    # hoja de contactos para elegir

Nota de PIL: un fill con alfa sobre un lienzo RGB **ignora el alfa**. El halo se dibuja en una
capa RGBA aparte y se compone con alpha_composite + GaussianBlur, o sale como un anillo de
borde duro.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFilter

W, H = 1600, 1000
FONDO = (15, 23, 42)
# (x, y, ancho, giro) de izquierda, centro y derecha
SITIOS = [(190, 235, 350, -5), (640, 160, 392, 0), (1120, 235, 350, 5)]


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def redondea(im, radio=30):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius=radio, fill=255)
    out = im.convert("RGBA")
    out.putalpha(m)
    return out


def portada(rutas, destino, acento=(34, 211, 238)):
    base = Image.new("RGBA", (W, H), (*FONDO, 255))
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse((W // 2 - 700, -260, W // 2 + 700, H + 260), fill=(*acento, 38))
    base = Image.alpha_composite(base, halo.filter(ImageFilter.GaussianBlur(180)))

    for ruta, (x, y, w, ang) in zip(rutas, SITIOS):
        im = Image.open(ruta).convert("RGB")
        h = int(im.size[1] * w / im.size[0])
        im = redondea(im.resize((w, h), Image.LANCZOS))
        im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
        pos = (x - (im.size[0] - w) // 2, y - (im.size[1] - h) // 2)

        sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        negra = Image.new("RGBA", im.size, (0, 0, 0, 255))
        negra.putalpha(im.split()[-1].point(lambda v: int(v * 0.55)))
        sombra.paste(negra, (pos[0] + 8, pos[1] + 24), negra)
        base = Image.alpha_composite(base, sombra.filter(ImageFilter.GaussianBlur(24)))
        base.paste(im, pos, im)

    os.makedirs(os.path.dirname(destino) or ".", exist_ok=True)
    base.convert("RGB").save(destino, quality=86, method=6)
    print(destino, os.path.getsize(destino) // 1024, "KB")


def hoja_contactos(raiz, destino, slugs, ancho=200):
    """Una fila por app con las capturas numeradas: sirve para elegir las tres mejores."""
    filas = []
    for s in slugs:
        d = os.path.join(raiz, s)
        ims = []
        for f in sorted(os.listdir(d)):
            if f.lower().endswith((".webp", ".png", ".jpg")):
                im = Image.open(os.path.join(d, f)).convert("RGB")
                ims.append((f, im.resize((ancho, int(im.size[1] * ancho / im.size[0])), Image.LANCZOS)))
        filas.append((s, ims))

    Wc = ancho * max(len(i) for _, i in filas) + 20
    Hc = sum(max(im.size[1] for _, im in i) + 40 for _, i in filas) + 20
    out = Image.new("RGB", (Wc, Hc), (18, 18, 18))
    d = ImageDraw.Draw(out)
    y = 10
    for s, ims in filas:
        d.text((8, y), s.upper(), fill=(255, 255, 255))
        y += 18
        x = 8
        for nombre, im in ims:
            out.paste(im, (x, y))
            d.text((x + 4, y + 4), nombre.rsplit(".", 1)[0], fill=(0, 255, 200))
            x += im.size[0] + 8
        y += max(im.size[1] for _, im in ims) + 24
    out.save(destino)
    print(destino, out.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__)
    elif a[0] == "--hoja":
        hoja_contactos(a[1], a[2], a[3:])
    else:
        carpeta, destino, acento = a[0], a[1], hex_rgb(a[2])
        rutas = [os.path.join(carpeta, n) for n in a[3:6]]
        if len(rutas) != 3:
            sys.exit("faltan las tres capturas: <izq> <centro> <der>")
        portada(rutas, destino, acento)
