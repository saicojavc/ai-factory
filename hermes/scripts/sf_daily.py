#!/usr/bin/env python3
"""stock-forecast diario en dos pasos: recolecta (determinista) y cierra (determinista).

El cron solo debe llamar al modelo para lo que el modelo sabe hacer: puntuar titulares.
Todo lo demás — descargar, agregar, simular, puntuar y redactar el mensaje — lo hace este script.

  python3 sf_daily.py collect           # baja datos, deja la bandeja compacta y la imprime
  python3 sf_daily.py finish            # puntúa con el archivo raw_<fecha>.json y compone el mensaje
"""
from __future__ import annotations

import json
import pathlib
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hb  # noqa: E402
import re
import subprocess
import sys

PROJ = pathlib.Path.home() / ".hermes/Hermes-invest/stock-forecast"
PY = PROJ / ".venv/bin/python"
DATA = PROJ / "data"
MAX_HEADLINES = 5       # por ticker: suficiente para el sentimiento, no infla el prompt
MAX_CHARS = 130         # por titular


def _run(*args: str, timeout: int = 300) -> tuple[int, str, str]:
    p = subprocess.run([str(PY), *args], cwd=PROJ, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def collect() -> int:
    rc, out, err = _run("run_daily.py", "fetch")
    if rc != 0:
        print(json.dumps({"status": "error", "step": "fetch", "detail": (err or out)[-400:]}))
        return 2
    _run("earnings.py")  # opcional: si falla, se sigue

    try:
        fetch = json.loads(out[out.index("{"):])
    except ValueError:
        fetch = {}
    day = fetch.get("date")
    if not day:
        print(json.dumps({"status": "error", "step": "fetch", "detail": "sin fecha en la salida"}))
        return 2

    hpath = DATA / "news" / f"headlines_{day}.json"
    if not hpath.exists():
        print(json.dumps({"status": "error", "step": "headlines", "detail": str(hpath)}))
        return 2
    raw = json.loads(hpath.read_text())["tickers"]

    inbox = {}
    trimmed = {}
    for ticker, items in raw.items():
        keep = (items or [])[:MAX_HEADLINES]
        trimmed[ticker] = keep          # el archivo de noticias se recorta igual que la bandeja:
        picked = []                     # `aggregate` valida el número de notas contra este archivo
        for it in keep:
            text = (it.get("headline") or "").strip()
            if len(text) > MAX_CHARS:
                text = text[:MAX_CHARS - 1] + "…"
            picked.append({"i": it.get("i"), "t": text})
        inbox[ticker] = picked

    hpath.write_text(json.dumps({"asof": day, "tickers": trimmed}, indent=1))

    ipath = DATA / "sentiment" / f"inbox_{day}.json"
    ipath.parent.mkdir(parents=True, exist_ok=True)
    ipath.write_text(json.dumps({"asof": day, "tickers": inbox,
                                  "errors": fetch.get("errors") or []}, indent=1))
    (DATA / "sentiment" / ".last_inbox").write_text(str(ipath))

    print(json.dumps({
        "status": "ok",
        "asof": day,
        "inbox": str(ipath),
        "scores_file_to_write": str(DATA / "sentiment" / f"raw_{day}.json"),
        "marker_file_to_write": str(DATA / "sentiment" / f"ready_{day}"),
        "counts": {t: len(v) for t, v in inbox.items()},
        "errors": fetch.get("errors") or [],
        "headlines": inbox,
    }, ensure_ascii=False))
    hb.mark("sf_daily")
    return 0


def _validate_scores(scores: dict, inbox: dict) -> list[str]:
    problems = []
    for ticker, items in inbox.items():
        got = scores.get(ticker)
        if not isinstance(got, list):
            problems.append(f"{ticker}: falta la lista")
            continue
        if len(got) != len(items):
            problems.append(f"{ticker}: {len(got)} notas para {len(items)} titulares")
            continue
        if not all(isinstance(x, (int, float)) and -1.0 <= x <= 1.0 for x in got):
            problems.append(f"{ticker}: notas fuera de [-1, 1]")
    return problems


def finish(dry_run: bool = False, sin_notas: bool = False) -> int:
    if sin_notas:
        rc, out, err = _run("run_daily.py", "fetch")
        if rc != 0:
            print(f"ERROR en fetch: {(err or out)[-300:]}")
            return 2
        import re as _re
        m = _re.search(r'"date":\s*"([0-9-]+)"', out)
        day = m.group(1) if m else None
        if not day:
            print("ERROR: no pude leer la fecha de fetch")
            return 2
        rc, out, err = _run("run_daily.py", "simulate", "--date", day, "--sentiment", "none")
        if rc != 0:
            print(f"ERROR en simulate: {(err or out)[-300:]}")
            return 2
        _run("run_daily.py", "score")
        return _imprimir_resumen(day)

    ptr = DATA / "sentiment" / ".last_inbox"
    if not ptr.exists():
        print("ERROR: no hay bandeja previa; corre `collect` primero.")
        return 2
    ipath = pathlib.Path(ptr.read_text().strip())
    inbox_doc = json.loads(ipath.read_text())
    day, inbox = inbox_doc["asof"], inbox_doc["tickers"]

    spath = DATA / "sentiment" / f"raw_{day}.json"
    if not spath.exists():
        print(f"ERROR: falta {spath} con las notas del modelo.")
        return 2
    scores = json.loads(spath.read_text())
    problems = _validate_scores(scores, inbox)
    if problems:
        print("ERROR: las notas no cuadran con la bandeja:\n- " + "\n- ".join(problems))
        return 2

    sim_args = ("run_daily.py", "simulate", "--date", day) + (("--no-log",) if dry_run else ())
    for step in (("run_daily.py", "aggregate", "--date", day), sim_args, ("run_daily.py", "score")):
        rc, out, err = _run(*step)
        if rc != 0:
            print(f"ERROR en {step[1]}: {(err or out)[-500:]}")
            return 2
        if step[1] == "simulate":
            report = out.strip()

    return _imprimir_resumen(day, dry_run=dry_run)


def _imprimir_resumen(day: str, dry_run: bool = False) -> int:
    # ── resumen para Jorge: cinco líneas, sin jerga ────────────────────────────
    import csv as _csv
    rows = []
    with (DATA / "predictions.csv").open(newline="") as fh:
        for r in _csv.DictReader(fh):
            if r["method"].endswith("_ctrl"):
                continue
            rows.append(r)

    hoy = [r for r in rows if r["asof"] == day]
    if not hoy:
        print("Sin predicciones nuevas hoy. El detalle está en data/reports/.")
        return 0
    hmax = max(int(r["horizon_days"]) for r in hoy)
    largas = {r["ticker"]: r for r in hoy if int(r["horizon_days"]) == hmax}

    def pct(r, k):
        return 100 * float(r[k])

    riesgo = sorted(largas.values(), key=lambda r: -pct(r, "prob_drop_5pct"))
    altos = [f"{r['ticker']} {pct(r,'prob_drop_5pct'):.0f} %" for r in riesgo[:3]]
    bajos = [f"{r['ticker']} {pct(r,'prob_drop_5pct'):.0f} %" for r in riesgo[-3:]]

    etiqueta = "~1 mes (20 sesiones)" if hmax >= 15 else f"~{hmax} días"
    out = [f"Hermes Invest · {day}", ""]
    out.append(f"En {etiqueta}, lo más expuesto a caer más de un 5 %: " + ", ".join(altos) + ".")
    out.append(f"Lo más tranquilo: " + ", ".join(reversed(bajos)) + ".")

    # cambio frente a la sesión anterior
    prev_days = sorted({r["asof"] for r in rows if r["asof"] < day})
    if prev_days:
        ayer = {r["ticker"]: r for r in rows if r["asof"] == prev_days[-1]
                and int(r["horizon_days"]) == hmax}
        cambios = []
        for t, r in largas.items():
            if t in ayer:
                d = pct(r, "prob_drop_5pct") - pct(ayer[t], "prob_drop_5pct")
                if abs(d) >= 8:
                    cambios.append((t, d))
        if cambios:
            cambios.sort(key=lambda x: -abs(x[1]))
            txt = ", ".join(f"{t} {'+' if d>0 else ''}{d:.0f} puntos" for t, d in cambios[:2])
            out.append(f"Movimiento frente a {prev_days[-1]}: {txt} de probabilidad de caída.")
        else:
            out.append(f"Frente a {prev_days[-1]}: sin cambios relevantes.")

    # estado de la evaluación, en una línea
    rc_s, out_s, _ = _run("run_daily.py", "score")
    if rc_s == 0:
        m = re.search(r"Pendientes de vencer: (\d+); la próxima vence en ~(\S+) \(([^)]+)\)", out_s)
        if m:
            out.append("")
            out.append(f"{m.group(1)} predicciones esperando resultado; la próxima se evalúa el {m.group(2)}.")

    out.append("")
    out.append(f"Detalle por valor: data/reports/{day}.md")
    print("\n".join(out).strip())
    return 0


def main() -> int:
    cmd = (sys.argv[1] if len(sys.argv) > 1 else "collect").lower()
    if cmd == "collect":
        return collect()
    if cmd in ("finish", "finish-dry"):
        return finish(dry_run=(cmd == "finish-dry"))
    print(f"uso: {sys.argv[0]} collect|finish")
    return 1


if __name__ == "__main__":
    sys.exit(main())
