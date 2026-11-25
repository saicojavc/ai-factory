#!/usr/bin/env python3
"""Paletas de color con criterio: roles, contraste y rampas en OKLCH.

Sin dependencias: convierte hex ↔ OKLCH, calcula contraste WCAG 2.2 y genera rampas
perceptualmente uniformes.

  python3 palette.py analizar "#1C1D21" "#C9CCD3" "#19D3C5"
  python3 palette.py rampa "#A8442A"
  python3 palette.py comprobar "#F6F3EC" "#14110F"
  python3 palette.py exportar "#A8442A" --nombre teja
"""
from __future__ import annotations
import argparse
import math

# ---------------------------------------------------------------- conversiones
def hex_a_rgb(h: str) -> tuple[int, int, int]:
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def rgb_a_hex(rgb) -> str:
    return "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, round(v))) for v in rgb))


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gamma(c: float) -> float:
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def luminancia(h: str) -> float:
    r, g, b = (_lin(v / 255) for v in hex_a_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a: str, b: str) -> float:
    la, lb = luminancia(a), luminancia(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def hex_a_oklch(h: str) -> tuple[float, float, float]:
    r, g, b = (_lin(v / 255) for v in hex_a_rgb(h))
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (v ** (1 / 3) if v > 0 else 0 for v in (l, m, s))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a_ = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_ = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return (L, math.hypot(a_, b_), math.degrees(math.atan2(b_, a_)) % 360)


def oklch_a_hex(L: float, C: float, H: float) -> str:
    h = math.radians(H)
    a, b = C * math.cos(h), C * math.sin(h)
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return rgb_a_hex([_gamma(v) * 255 for v in (r, g, bb)])


# ---------------------------------------------------------------- ayudas
def nombre_hue(H: float, C: float = 1.0) -> str:
    if C < 0.035:
        return "neutro cálido" if 20 <= H < 130 else "neutro frío"
    franjas = [(15, "rojo"), (45, "naranja"), (70, "amarillo"), (100, "lima"),
               (150, "verde"), (185, "verde azulado"), (215, "cian"), (260, "azul"),
               (290, "violeta"), (330, "magenta"), (361, "rojo")]
    for limite, nombre in franjas:
        if H < limite:
            return nombre
    return "rojo"


def rol(L: float, C: float) -> str:
    if L > 0.93:
        return "fondo"
    if L > 0.80 and C < 0.04:
        return "superficie"
    if L < 0.32:
        return "texto" if C < 0.05 else "texto/acento oscuro"
    if L > 0.75:
        return "acento claro"
    return "acento" if C > 0.08 else "neutro medio"


def ordenar(cols: list[str]):
    info = []
    for c in cols:
        L, C, H = hex_a_oklch(c)
        info.append({"hex": c.upper(), "L": L, "C": C, "H": H, "rol": rol(L, C)})
    return sorted(info, key=lambda x: -x["L"])


# ---------------------------------------------------------------- comandos
def analizar(cols: list[str]) -> None:
    info = ordenar(cols)
    print(f"\n{'HEX':<9}{'ROL':<20}{'L':>6}{'C':>7}{'H':>6}  {'tono':<15}{'lum':>6}")
    for i in info:
        print(f"{i['hex']:<9}{i['rol']:<20}{i['L']:>6.3f}{i['C']:>7.3f}{i['H']:>6.0f}  "
              f"{nombre_hue(i['H'], i['C']):<15}{luminancia(i['hex']):>6.3f}")

    print("\nContraste (WCAG 2.2: 4.5 texto normal, 3.0 texto grande y bordes de UI):")
    print("        " + "".join(f"{i['hex']:>10}" for i in info))
    for a in info:
        fila = f"{a['hex']:>8}"
        for b in info:
            r = contraste(a["hex"], b["hex"])
            marca = "A" if r >= 7 else ("a" if r >= 4.5 else ("·" if r >= 3 else " "))
            fila += f"{r:>9.1f}{marca}"
        print(fila)
    print("  A = AAA (7+) · a = AA (4.5+) · · = solo texto grande/UI (3+) · en blanco = no usable para texto")

    hues = [i["H"] for i in info if i["C"] > 0.03]
    if len(hues) >= 2:
        dif = min(abs(hues[0] - hues[-1]), 360 - abs(hues[0] - hues[-1]))
        print(f"\nRelación de tonos: {round(dif)}° entre los extremos → ", end="")
        if dif < 20:
            print("análoga (un solo tono, se separa por luminancia)")
        elif dif < 60:
            print("análoga amplia")
        elif dif < 100:
            print("intermedia")
        elif dif < 160:
            print("tríada/contraste parcial")
        else:
            print("complementaria (tensión máxima: reservar el saturado para el acento)")


def rampa(base: str, pasos: int = 11) -> None:
    L0, C0, H = hex_a_oklch(base)
    print(f"\nRampa desde {base.upper()}  (L={L0:.3f} C={C0:.3f} H={H:.0f}°)\n")
    escala = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
    for i, etiqueta in enumerate(escala[:pasos]):
        t = i / (pasos - 1)
        L = 0.985 - t * 0.76                     # de casi blanco a casi negro
        # la croma sube hacia el centro y baja en los extremos: así no hay pasteles sucios
        curva = math.sin(math.pi * t) ** 0.7
        C = max(0.004, C0 * (0.35 + 0.75 * curva))
        if etiqueta == 500:
            L, C = L0, C0                        # el paso 500 es el color original
        print(f"  {etiqueta:>3}  {oklch_a_hex(L, C, H)}   L={L:.3f} C={C:.3f}")


def comprobar(fondo: str, texto: str) -> None:
    r = contraste(fondo, texto)
    print(f"\n{texto.upper()} sobre {fondo.upper()}: {r:.2f}:1")
    print("  texto normal (AA 4.5):", "pasa" if r >= 4.5 else "NO pasa")
    print("  texto grande (AA 3.0):", "pasa" if r >= 3 else "NO pasa")
    print("  UI/bordes (3.0):     ", "pasa" if r >= 3 else "NO pasa")
    print("  AAA (7.0):           ", "pasa" if r >= 7 else "NO pasa")
    if r < 3:
        print("  → úsalo como relleno con texto encima, no como texto")


def exportar(base: str, nombre: str) -> None:
    L0, C0, H = hex_a_oklch(base)
    escala = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
    lineas = [f":root {{"]
    for i, etiqueta in enumerate(escala):
        t = i / (len(escala) - 1)
        L = 0.985 - t * 0.76
        C = max(0.004, C0 * (0.35 + 0.75 * math.sin(math.pi * t) ** 0.7))
        if etiqueta == 500:
            L, C = L0, C0
        lineas.append(f"  --{nombre}-{etiqueta}: {oklch_a_hex(L, C, H)};")
    lineas.append("}")
    print("\n".join(lineas))
    print("\n/* tailwind.config.js */")
    print(f"colors: {{ {nombre}: {{ " +
          ", ".join(f"{e}: 'var(--{nombre}-{e})'" for e in escala) + " } }")




def generar(desde: str | None, tono: float | None, oscuro: bool, nombre: str) -> None:
    """Paleta de cinco roles a partir de un acento (o de un tono suelto)."""
    if desde:
        _, C0, H = hex_a_oklch(desde)
    else:
        C0, H = 0.15, float(tono)
    C0 = max(C0, 0.12)          # un acento por debajo de 0.12 no se lee como acento

    if oscuro:
        roles = [
            ("fondo",       0.170, 0.012),
            ("superficie",  0.235, 0.016),
            ("tinta",       0.940, 0.018),
            ("tinta-suave", 0.720, 0.030),
            ("acento",      0.700, C0 * 0.80),
        ]
    else:
        roles = [
            ("fondo",       0.965, 0.010),
            ("superficie",  0.930, 0.014),
            ("tinta",       0.260, 0.018),
            ("tinta-suave", 0.500, 0.030),
            ("acento",      0.520, C0),
        ]

    hexes = {n: oklch_a_hex(L, C, H) for n, L, C in roles}
    print(f"\nPaleta {'oscura' if oscuro else 'clara'} · tono base {H:.0f}° ({nombre_hue(H, C0)})\n")
    for n, L, C in roles:
        print(f"  {n:<12} {hexes[n]}   L={L:.2f} C={C:.3f}   {nombre_hue(H, C)}")

    fondo, tinta, suave, acento, sup = (hexes["fondo"], hexes["tinta"],
                                        hexes["tinta-suave"], hexes["acento"], hexes["superficie"])

    print("\nComprobación de los pares que de verdad se usan:")
    pares = [
        ("tinta sobre fondo", tinta, fondo, 7.0),
        ("tinta suave sobre fondo", suave, fondo, 4.5),
        ("tinta sobre superficie", tinta, sup, 7.0),
        ("acento sobre fondo (solo relleno)", acento, fondo, 3.0),
    ]
    # sobre un relleno de acento, el texto puede ser claro u oscuro: se elige el que pase
    r_tinta, r_papel = contraste(tinta, acento), contraste(fondo, acento)
    if max(r_tinta, r_papel) >= 4.5:
        cual = "la tinta" if r_tinta >= r_papel else "el color del fondo"
        pares.append((f"texto sobre acento → usa {cual}", tinta if r_tinta >= r_papel else fondo, acento, 4.5))
    for etiqueta, a, b, minimo in pares:
        r = contraste(a, b)
        estado = "pasa" if r >= minimo else "NO pasa"
        nota = "" if r >= minimo else "  → ajustar L del par"
        print(f"  {etiqueta:<36} {r:>5.2f}:1  (mín {minimo})  {estado}{nota}")

    print("\nVariables CSS:")
    print(":root {")
    for n in ("fondo", "superficie", "tinta", "tinta-suave", "acento"):
        print(f"  --{nombre}-{n}: {hexes[n]};")
    print("}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Paletas con criterio: roles, contraste y OKLCH.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("analizar", help="roles, OKLCH y matriz de contraste")
    a1.add_argument("colores", nargs="+")
    a2 = sub.add_parser("rampa", help="rampa 50-950 desde un color")
    a2.add_argument("base")
    a3 = sub.add_parser("comprobar", help="contraste de una pareja")
    a3.add_argument("fondo")
    a3.add_argument("texto")
    a4 = sub.add_parser("exportar", help="variables CSS y Tailwind")
    a4.add_argument("base")
    a4.add_argument("--nombre", default="color")
    a5 = sub.add_parser("generar", help="paleta de cinco roles desde un acento")
    a5.add_argument("--desde", help="hex del acento")
    a5.add_argument("--tono", type=float, help="tono 0-360 si no hay hex")
    a5.add_argument("--oscuro", action="store_true")
    a5.add_argument("--nombre", default="color")
    a = ap.parse_args()

    if a.cmd == "analizar":
        analizar(a.colores)
    elif a.cmd == "rampa":
        rampa(a.base)
    elif a.cmd == "comprobar":
        comprobar(a.fondo, a.texto)
    elif a.cmd == "exportar":
        exportar(a.base, a.nombre)
    elif a.cmd == "generar":
        generar(a.desde, a.tono, a.oscuro, a.nombre)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
