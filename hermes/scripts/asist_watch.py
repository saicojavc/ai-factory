#!/usr/bin/env python3
"""Ejecutor genérico de vigilantes de UNA PASADA (solo librería estándar).

Cada vigilante es un comando que se ejecuta, termina, y:
  - no imprime nada            -> no hay novedad
  - imprime texto en stdout    -> es la alerta que se entrega por Telegram
  - sale con código != 0       -> se avisa del fallo (con enfriamiento)

Sirve para scripts que se ejecutan y terminan. NO es para procesos que corren
siempre (como un vigila.js con bucle propio): esos van como servicio systemd y se
supervisan con asist_healthcheck.py.

Uso:
  asist_watch.py                      # ejecuta los vigilantes que ya les toca
  asist_watch.py --list               # lista vigilantes y su estado
  asist_watch.py --only NOMBRE --force  # ejecuta uno ya, ignorando intervalo/enfriamiento
Con cron de Hermes en modo --no-agent: el stdout se entrega tal cual; vacío = silencio.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HOME = os.path.expanduser(os.environ.get("ASIST_HOME", "~/asistente"))
CONF = f"{HOME}/config/watch.json"
STATE = f"{HOME}/data/watch_state.json"


def load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_state(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=1)
    os.replace(tmp, STATE)


def run_one(w, st, force):
    name = w["name"]
    s = st.setdefault(name, {})
    now = time.time()
    if not force and now - s.get("last_run", 0) < w.get("every_minutes", 10) * 60:
        return None
    s["last_run"] = now
    cwd = os.path.expanduser(w.get("cwd") or "~")
    try:
        p = subprocess.run(
            w["command"], cwd=cwd, capture_output=True, text=True,
            timeout=int(w.get("timeout_s", 120)),
        )
    except subprocess.TimeoutExpired:
        return alert(w, s, now, force, "timeout", f"⚠ {name}: se pasó del tiempo límite ({w.get('timeout_s', 120)} s).")
    except OSError as e:
        return alert(w, s, now, force, "oserror", f"⚠ {name}: no se pudo ejecutar ({e}).")

    out = (p.stdout or "").strip()
    if p.returncode != 0:
        tail = (p.stderr or out or "").strip()[-400:]
        return alert(w, s, now, force, f"exit{p.returncode}", f"⚠ {name} falló (exit {p.returncode}):\n{tail}")
    if not out:
        s["last_alert_hash"] = ""  # volvió a la normalidad: la próxima alerta sí debe avisar
        return None
    return alert(w, s, now, force, hashlib.sha1(out.encode()).hexdigest(), f"🔔 {name}:\n{out}")


def alert(w, s, now, force, sig, text):
    cooldown = w.get("cooldown_min", 360) * 60
    if not force and s.get("last_alert_hash") == sig and now - s.get("last_alert_ts", 0) < cooldown:
        return None
    s["last_alert_hash"] = sig
    s["last_alert_ts"] = now
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    cfg = json.load(open(CONF, encoding="utf-8"))
    st = load_state()
    watches = [w for w in cfg["watches"] if (w.get("enabled", True) or a.only == w["name"])]

    if a.list:
        for w in cfg["watches"]:
            s = st.get(w["name"], {})
            last = time.strftime("%F %T", time.localtime(s["last_run"])) if s.get("last_run") else "nunca"
            print(f"{w['name']:<20} enabled={w.get('enabled', True)!s:<5} cada {w.get('every_minutes', 10)} min  última={last}")
        return

    if a.only:
        watches = [w for w in watches if w["name"] == a.only]
        if not watches:
            print(f"No existe el vigilante '{a.only}'.", file=sys.stderr)
            sys.exit(2)

    msgs = [m for w in watches if (m := run_one(w, st, a.force or bool(a.only)))]
    save_state(st)
    if msgs:
        print("\n\n".join(msgs))


if __name__ == "__main__":
    main()

# ── latido (añadido 2026-11-03): prueba de que este job corrió y terminó ──
try:
    import pathlib as _pl
    import sys as _sys
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
    import hb as _hb
    _hb.mark("asist_watch")
except Exception:  # un fallo del latido nunca debe tumbar el job
    pass
