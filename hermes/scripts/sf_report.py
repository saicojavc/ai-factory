#!/usr/bin/env python3
"""Informe diario de acciones sin modelo: descarga, simula sin noticias y publica.

El factor de noticias no aportó nada medible (t≈0,29) y era la única puerta por la que un
titular externo entraba al sistema. Fuera del camino diario: sin modelo no hay inyección, no
hay marcador y no hay segundo job. El experimento de sentimiento puede volver aparte.
"""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hb  # noqa: E402
import sf_daily  # noqa: E402


def main() -> int:
    rc = sf_daily.finish(sin_notas=True)
    if rc == 0:
        hb.mark("sf_daily")
    else:
        hb.mark("sf_daily", "fail", f"finish devolvió {rc}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
