#!/usr/bin/env python3
"""Libro de operación (modo sombra): hechos del día y verificación del informe.

  python3 tr_daily.py            # collect: `trade.py report` y resumen compacto
  python3 tr_daily.py finish     # `trade.py check-brief`: ¿los números del informe cuadran?
"""
from __future__ import annotations

import json
import pathlib
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hb  # noqa: E402
import subprocess
import sys

PROJ = pathlib.Path.home() / ".hermes/Hermes-invest/stock-forecast"
PY = PROJ / ".venv/bin/python"
DATA = PROJ / "data"


def _run(*args: str, timeout: int = 300) -> tuple[int, str, str]:
    p = subprocess.run([str(PY), *args], cwd=PROJ, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def collect() -> int:
    rc, out, err = _run("trade.py", "report")
    if rc != 0:
        print(f"ERROR en `trade.py report`: {(err or out)[-400:]}")
        return 2
    path = DATA / "briefs" / "trading_facts.json"
    if not path.exists():
        print(f"ERROR: no se escribió {path}")
        return 2
    f = json.loads(path.read_text())
    today = f.get("today") or []
    print(json.dumps({
        "status": "ok",
        "asof": f.get("asof"),
        "dias_registrados": f.get("days_recorded"),
        "equity_usd": f.get("equity_usd"),
        "retorno_desde_inicio_pct": round(100 * (f.get("return_since_start") or 0), 2),
        "max_drawdown_pct": round(100 * (f.get("max_drawdown") or 0), 2),
        "cash_usd": f.get("cash_usd"),
        "ordenes_totales": f.get("orders_total"), "ejecuciones": f.get("fills_total"),
        "posiciones": f.get("positions"),
        "propuestas_hoy": today,
        "vetos": f.get("veto_counts"),
        "kill_switch": f.get("kill_switch"),
        "benchmark": f.get("benchmark"),
        "ruta_hechos": str(path),
        "archivo_informe": str(DATA / "briefs" / f"trading_{f.get('asof')}.json"),
    }, ensure_ascii=False, indent=1))
    return 0


def _fmt(x, dec: int = 0) -> str:
    """Número en formato español: 6.000 y 1.141 (miles con punto)."""
    return f"{x:,.{dec}f}".replace(",", "\u00a0").replace(".", ",").replace("\u00a0", ".")


def report() -> int:
    """Informe corto del libro en sombra: qué pasó hoy y si algo está bloqueado."""
    rc, out, err = _run("trade.py", "report")
    if rc != 0:
        print(f"No pude calcular el libro: {(err or out)[-200:]}")
        return 2
    f = json.loads((DATA / "briefs" / "trading_facts.json").read_text())
    kill = f.get("kill_switch") or {}
    equity = f.get("equity_usd") or 0
    ret = 100 * (f.get("return_since_start") or 0)
    cash = f.get("cash_usd") or 0
    pos = f.get("positions") or []
    hoy = f.get("today") or []

    lineas = [f"Libro en sombra · {f.get('asof')}"]
    if kill.get("active"):
        lineas.append(f"FRENO DE EMERGENCIA ACTIVO desde {kill.get('since')}: no se opera. "
                      f"Motivo: {kill.get('reason') or 'no registrado'}.")

    aprobadas = [p for p in hoy if p.get("approved")]
    vetadas = [p for p in hoy if not p.get("approved")]
    if aprobadas:
        detalle = ", ".join(f"{p['qty']:g} de {p['ticker']}" for p in aprobadas)
        palabra = "compra" if len(aprobadas) == 1 else "compras"
        lineas.append(f"Hoy el guardián aprobó {len(aprobadas)} {palabra}: {detalle}.")
    if vetadas:
        motivos = sorted({m for p in vetadas for m in (p.get("veto_reasons") or [])})
        lineas.append(f"Vetó {len(vetadas)}: {', '.join(motivos) or 'sin motivo registrado'}.")
    if not aprobadas and not vetadas:
        lineas.append("Hoy no hubo ninguna operación propuesta.")

    signo = "+" if ret >= 0 else "-"
    lineas.append(f"El libro vale {_fmt(equity)} $ ({signo}{_fmt(abs(ret), 2)} % desde el inicio), con "
                  f"{100*cash/equity if equity else 0:.0f} % en efectivo.")
    if pos:
        lineas.append("Abierto: " + ", ".join(p["ticker"] for p in pos) + ".")
    hb.mark("tr_report")
    print("\n".join(lineas))
    return 0


def finish() -> int:
    rc, out, err = _run("trade.py", "check-brief")
    print((out or err).strip())
    return 0 if rc == 0 else 1


def main() -> int:
    cmd = (sys.argv[1] if len(sys.argv) > 1 else "collect").lower()
    if cmd == "report":
        return report()
    return finish() if cmd == "finish" else collect()


if __name__ == "__main__":
    sys.exit(main())
