#!/usr/bin/env python3
"""Genera el banner del README de perfil de GitHub, en claro y oscuro.

GitHub no admite CSS en un README, así que el diseño vive dentro de una imagen.
El SVG va como ARCHIVO en el repo (`assets/banner-light.svg`, `assets/banner-dark.svg`)
y el README lo referencia con <picture>: el SVG pegado en línea lo elimina el sanitizador
de GitHub y solo queda texto plano.

Uso:
    python3 github-banner.py                 # escribe banner-light.svg y banner-dark.svg
    python3 github-banner.py --nombre "Ana Ruiz" --rol "ANDROID ENGINEER · MIAMI, FL"

Paleta del portfolio: papel #F6F3EC, tinta #14110F, acento teja #A8442A.
"""
import argparse
from pathlib import Path

PLANTILLA = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{alt}">
  <rect width="{w}" height="{h}" fill="{bg}"/>
  <rect x="26.5" y="26.5" width="{w_in}" height="{h_in}" fill="none" stroke="{ink}" stroke-opacity="0.13" stroke-width="1"/>

  <text x="72" y="106" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
        font-size="14" letter-spacing="4.4" fill="{accent}">{rol}</text>

  <text x="72" y="190" font-family="Georgia, 'Times New Roman', serif" font-size="64" fill="{ink}">{linea1}</text>
  <text x="72" y="254" font-family="Georgia, 'Times New Roman', serif" font-size="64" font-style="italic" fill="{accent}">{linea2}</text>

  <line x1="72" y1="292" x2="{right}" y2="292" stroke="{ink}" stroke-opacity="0.12" stroke-width="1"/>

  <text x="72" y="322" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
        font-size="12.5" letter-spacing="2.4" fill="{muted}">{stack}</text>
  <text x="{right}" y="322" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
        font-size="12.5" letter-spacing="2.4" fill="{accent}">{sello}</text>

  <g fill="{accent}" opacity="0.9">
    <rect x="1004" y="88" width="11" height="88"/><rect x="1023" y="88" width="4" height="88"/>
    <rect x="1035" y="88" width="17" height="88"/><rect x="1060" y="88" width="4" height="88"/>
    <rect x="1072" y="88" width="11" height="88"/><rect x="1091" y="88" width="4" height="88"/>
    <rect x="1103" y="88" width="22" height="88"/><rect x="1133" y="88" width="11" height="88"/>
    <rect x="1152" y="88" width="4" height="88"/><rect x="1164" y="88" width="15" height="88"/>
  </g>
  <text x="1004" y="206" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
        font-size="11" letter-spacing="2.2" fill="{muted}">{marca}</text>
</svg>
"""


def escribir(destino: Path, **colores) -> None:
    destino.write_text(PLANTILLA.format(**colores), encoding="utf-8")
    print("·", destino.name)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--nombre", default="Jorge Adrián Valdés Camacho")
    ap.add_argument("--rol", default="ANDROID ENGINEER · MIAMI, FL")
    ap.add_argument("--stack", default="KOTLIN · JETPACK COMPOSE · CLEAN ARCHITECTURE")
    ap.add_argument("--sello", default="AUTHORIZED TO WORK IN THE US")
    ap.add_argument("--marca", default="SCAN · BUILD · SHIP")
    ap.add_argument("--salida", default=".")
    args = ap.parse_args()

    partes = args.nombre.split()
    linea1, linea2 = " ".join(partes[:2]), " ".join(partes[2:]) or ""
    base = dict(w=1280, h=360, w_in=1227, h_in=307, right=1208, alt=args.nombre,
                rol=args.rol, linea1=linea1, linea2=linea2, stack=args.stack,
                sello=args.sello, marca=args.marca)
    destino = Path(args.salida)
    escribir(destino / "banner-light.svg", bg="#F6F3EC", ink="#14110F", accent="#A8442A", muted="#57504A", **base)
    escribir(destino / "banner-dark.svg", bg="#14110F", ink="#F6F3EC", accent="#CF6B48", muted="#B9B2A6", **base)


if __name__ == "__main__":
    main()
