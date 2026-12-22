#!/usr/bin/env python3
"""Valida memorandos de departamento y genera el índice.

Un memorando sin contrato no cuenta como entregado: sin departamento, fecha, fuentes y veredicto
no se puede auditar ni buscar después.

  memo_check.py <fichero.md>   # valida uno
  memo_check.py --all          # valida todos los runs/ y regenera INDEX.md
"""
from __future__ import annotations

import datetime as dt
import pathlib
import re
import sys

DEPTS = pathlib.Path.home() / ".hermes/skills/departments"
REQUIRED = ["departamento", "fecha", "veredicto", "confianza", "fuentes", "pendiente_de_verificar"]
VEREDICTOS = {"GO", "VALIDATE FIRST", "STOP", "NO APLICA"}


def leer(path: pathlib.Path) -> tuple[dict, str]:
    txt = path.read_text(encoding="utf-8", errors="ignore")
    m = re.match(r"^---\n(.*?)\n---\n?", txt, re.S)
    if not m:
        return {}, txt
    meta: dict[str, str] = {}
    clave = None
    for linea in m.group(1).splitlines():
        if re.match(r"^[a-z_]+:", linea):
            clave, _, valor = linea.partition(":")
            meta[clave.strip()] = valor.strip().strip('"')
        elif clave and linea.strip().startswith("-"):
            meta[clave] = (meta[clave] + " " + linea.strip("- ")).strip()
    return meta, txt[m.end():]


def validar(path: pathlib.Path) -> list[str]:
    meta, _ = leer(path)
    faltan = [k for k in REQUIRED if not meta.get(k)]
    problemas = [f"falta `{k}`" for k in faltan]
    if meta.get("fecha") and not re.match(r"^\d{4}-\d{2}-\d{2}$", meta["fecha"]):
        problemas.append(f"fecha no ISO: {meta['fecha']}")
    if meta.get("veredicto") and meta["veredicto"].upper() not in VEREDICTOS:
        problemas.append(f"veredicto no permitido: {meta['veredicto']}")
    if meta.get("confianza") and not re.match(r"^(alta|media|baja)$", meta["confianza"].lower()):
        problemas.append(f"confianza no es alta/media/baja: {meta['confianza']}")
    return problemas


def indexar() -> int:
    filas = ["# Índice de memorandos", "",
             "Generado por `memo_check.py --all`. No editar a mano.", "",
             "| fecha | departamento | tema | veredicto | ruta |",
             "|---|---|---|---|---|"]
    total = invalidos = 0
    for dept in sorted(p.name for p in DEPTS.iterdir() if p.is_dir()):
        for memo in sorted((DEPTS / dept / "runs").glob("*.md")) if (DEPTS / dept / "runs").exists() else []:
            if memo.name == "INDEX.md":
                continue
            total += 1
            meta, _ = leer(memo)
            probs = validar(memo)
            if probs:
                invalidos += 1
            filas.append(f"| {meta.get('fecha', '?')} | {dept} | {memo.stem} | "
                         f"{meta.get('veredicto', '—')} | {memo.relative_to(DEPTS)} |")
    (DEPTS / "INDEX.md").write_text("\n".join(filas) + "\n")
    print(f"{total} memorando(s), {invalidos} fuera de contrato. Índice en {DEPTS / 'INDEX.md'}")
    return 0


def main() -> int:
    if "--all" in sys.argv:
        return indexar()
    if len(sys.argv) < 2:
        print("uso: memo_check.py <fichero.md> | --all")
        return 1
    path = pathlib.Path(sys.argv[1]).expanduser()
    probs = validar(path)
    if probs:
        print(f"NO VÁLIDO: {path.name}")
        for p in probs:
            print(f"- {p}")
        return 1
    print(f"válido: {path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
