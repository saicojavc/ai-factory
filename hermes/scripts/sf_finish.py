#!/usr/bin/env python3
"""Cierre del informe de acciones, sin modelo y sin depender del reloj.

El job de las 17:00 ya no tiene shell: solo escribe el JSON de notas y un marcador de
finalización. Este script corre después y decide:

  · marcador + notas válidas → cierra el informe y late
  · sin marcador o notas inválidas → **avisa del fallo** (nunca silencio)

Así no hay carrera: si el modelo tarda, el marcador no está y el fallo es visible; no se cierra
un informe con datos viejos.
"""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hb  # noqa: E402

PROJ = pathlib.Path.home() / ".hermes/Hermes-invest/stock-forecast"
DATA = PROJ / "data"


def validar(scores, inbox) -> list[str]:
    """El contrato: exactamente un número en [-1,1] por titular, y nada más.

    Cualquier otra cosa (texto, números fuera de rango, tickers de más o de menos) invalida el
    informe. Es lo que impide que una instrucción colada en un titular acabe en el mensaje.
    """
    problemas: list[str] = []
    if not isinstance(scores, dict):
        return ["el fichero de notas no es un objeto {ticker: [notas]}"]
    for ticker, items in inbox["tickers"].items():
        v = scores.get(ticker)
        if not isinstance(v, list):
            problemas.append(f"{ticker}: falta la lista de notas")
        elif len(v) != len(items):
            problemas.append(f"{ticker}: {len(v)} notas para {len(items)} titulares")
        elif not all(isinstance(x, (int, float)) and not isinstance(x, bool)
                     and -1.0 <= x <= 1.0 for x in v):
            problemas.append(f"{ticker}: notas fuera de [-1,1] o no numéricas")
    sobra = set(scores) - set(inbox["tickers"])
    if sobra:
        problemas.append(f"tickers no pedidos: {', '.join(sorted(sobra))}")
    return problemas


def main() -> int:
    ptr = DATA / "sentiment" / ".last_inbox"
    if not ptr.exists():
        hb.mark("sf_daily", "fail", "sin bandeja previa")
        print("⚠️ No hay bandeja de titulares: el recolector de las 17:00 no corrió.")
        return 0

    inbox = json.loads(pathlib.Path(ptr.read_text().strip()).read_text())
    day = inbox["asof"]
    marcador = DATA / "sentiment" / f"ready_{day}"
    notas = DATA / "sentiment" / f"raw_{day}.json"

    if not marcador.exists():
        hb.mark("sf_daily", "fail", "el modelo no dejó marcador")
        print(f"⚠️ El informe de {day} no se cerró: el modelo no dejó el marcador de finalización.")
        print("El recolector sí corrió. Revisa la ejecución de las 17:00 antes de fiarte del dato.")
        return 0

    if not notas.exists():
        hb.mark("sf_daily", "fail", "sin fichero de notas")
        print(f"⚠️ Marcador presente pero falta {notas.name}: no hay notas que agregar.")
        return 0

    # validación estricta antes de cerrar: solo ids y números en rango
    try:
        problemas = validar(json.loads(notas.read_text()), inbox)
    except ValueError:
        problemas = ["el fichero de notas no es JSON válido"]

    if problemas:
        hb.mark("sf_daily", "fail", "; ".join(problemas)[:180])
        print("⚠️ Las notas del modelo no pasan la validación; no cierro el informe.")
        for p in problemas[:6]:
            print(f"- {p}")
        return 0

    import subprocess
    p = subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "sf_daily.py"), "finish"],
                       capture_output=True, text=True, timeout=600)
    if p.returncode != 0:
        hb.mark("sf_daily", "fail", (p.stdout or p.stderr)[:180])
        print("⚠️ El cierre falló:")
        print((p.stdout or p.stderr).strip()[:800])
        return 0

    marcador.unlink(missing_ok=True)      # un marcador viejo no puede validar otro informe
    hb.mark("sf_daily")
    print(p.stdout.strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
