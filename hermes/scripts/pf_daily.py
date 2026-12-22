#!/usr/bin/env python3
"""Cartera diaria: recolecta hechos, redacta el informe o verifica el del modelo.

  python3 pf_daily.py            # collect: refresca data/briefs/portfolio_facts.json y lo resume
  python3 pf_daily.py finish     # verifica que los números del informe están en los datos\n  python3 pf_daily.py report     # informe completo sin modelo (cron no_agent)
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


def _last_history_date() -> str | None:
    best = None
    for f in (DATA / "history").glob("*.csv"):
        try:
            last = f.read_text().strip().splitlines()[-1].split(",")[0]
        except (IndexError, OSError):
            continue
        if best is None or last > best:
            best = last
    return best


def collect() -> int:
    rc, out, err = _run("portfolio.py", "brief")
    if rc != 0:
        print(f"ERROR en `portfolio.py brief`: {(err or out)[-400:]}")
        return 2
    facts_path = DATA / "briefs" / "portfolio_facts.json"
    if not facts_path.exists():
        print(f"ERROR: no se escribió {facts_path}")
        return 2
    f = json.loads(facts_path.read_text())

    hist = _last_history_date()
    fresh = bool(f.get("asof")) and (hist == f["asof"])

    pf = f.get("portfolio") or {}
    rows = []
    for p in f.get("positions") or []:
        rows.append({
            "t": p["ticker"], "usd": p["amount"], "w": round(p["weight"], 3),
            "malo": round(p["bad_loss"], 1), "riesgo": round(p["risk_share"], 3),
            "vol_pct": round(p["vol_percentile"], 2),
            "delta_sugerido": round(p.get("suggested_delta", 0), 0),
            "earnings": (p.get("earnings") or {}).get("date"),
        })

    print(json.dumps({
        "status": "ok" if fresh else "datos_viejos",
        "asof": f.get("asof"), "ultima_fecha_historial": hist,
        "horizonte_dias": f.get("horizon_days"),
        "total_usd": f.get("total_usd"), "presupuesto_riesgo_usd": f.get("risk_budget_usd"),
        "cartera": {"malo_1_de_20": round(pf.get("bad_loss", 0), 1),
                    "rango_normal": [round(pf.get("normal_low", 0), 1), round(pf.get("normal_high", 0), 1)],
                    "prob_pasarse_del_presupuesto": pf.get("prob_over_budget"),
                    "correlacion_media": round(pf.get("avg_correlation", 0), 2)},
        "posiciones": rows,
        "sugerencia": f.get("suggestion"),
        "banderas": f.get("flags") or [],
        "avisos": f.get("warnings") or [],
        "ruta_hechos": str(facts_path),
        "archivo_informe": str(DATA / "briefs" / f"portfolio_{f.get('asof')}.json"),
    }, ensure_ascii=False, indent=1))
    return 0


def _fmt(x, dec: int = 0) -> str:
    """Número en formato español: 6.000 y 1.141 (miles con punto)."""
    return f"{x:,.{dec}f}".replace(",", "\u00a0").replace(".", ",").replace("\u00a0", ".")


def report() -> int:
    """Informe corto para Jorge: qué duele, cuánto, y qué hacer. Sin jerga."""
    rc, out, err = _run("portfolio.py", "brief")
    if rc != 0:
        print(f"No pude calcular la cartera: {(err or out)[-200:]}")
        return 2
    f = json.loads((DATA / "briefs" / "portfolio_facts.json").read_text())
    hist = _last_history_date()
    if hist != f.get("asof"):
        print(f"Los datos no son de hoy (último día con precios: {hist}). No publico informe.")
        return 0

    pf = f.get("portfolio") or {}
    pos = f.get("positions") or []
    total = f.get("total_usd") or 0
    budget = f.get("risk_budget_usd") or 0
    bad = pf.get("bad_loss") or 0
    lo, hi = pf.get("normal_low") or 0, pf.get("normal_high") or 0

    lineas = [f"Cartera · {f.get('asof')} — {_fmt(total)} $ en {len(pos)} valores"]

    if pos:
        peor = max(pos, key=lambda p: p.get("risk_share") or 0)
        lineas.append(f"{peor['ticker']} es lo que más te puede doler: se lleva "
                      f"{100*(peor.get('risk_share') or 0):.0f} % del riesgo con "
                      f"{100*(peor.get('weight') or 0):.0f} % del dinero.")
    dentro = "cabe en tu presupuesto" if bad <= budget else "se pasa de tu presupuesto"
    lineas.append(f"En un mes malo (1 de cada 20) perderías unos {_fmt(bad)} $, y tu límite "
                  f"son {_fmt(budget)} $: {dentro}.")
    lineas.append(f"Lo normal sería moverte entre {_fmt(lo) if lo >= 0 else '-' + _fmt(abs(lo))} $ "
                  f"y {_fmt(hi) if hi >= 0 else '-' + _fmt(abs(hi))} $.")

    peor_delta = min(pos, key=lambda p: p.get("suggested_delta") or 0) if pos else None
    if peor_delta and (peor_delta.get("suggested_delta") or 0) < 0:
        lineas.append(f"Acción, si haces una: recortar {peor_delta['ticker']} hasta unos "
                      f"{_fmt(peor_delta['suggested_amount'])} $. Dímelo y te doy el reequilibrio completo.")

    con_resultados = [p["ticker"] for p in pos if (p.get("earnings") or {}).get("in_window")]
    lineas.append("Resultados de empresas esta semana: " +
                  (", ".join(con_resultados) if con_resultados else "ninguno."))
    hb.mark("pf_report")
    print("\n".join(lineas))
    return 0


def finish() -> int:
    rc, out, err = _run("portfolio.py", "check")
    print((out or err).strip())
    return 0 if rc == 0 else 1


def main() -> int:
    cmd = (sys.argv[1] if len(sys.argv) > 1 else "collect").lower()
    if cmd == "report":
        return report()
    return finish() if cmd == "finish" else collect()


if __name__ == "__main__":
    sys.exit(main())
