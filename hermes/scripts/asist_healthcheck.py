#!/usr/bin/env python3
"""Supervisión de procesos que corren siempre (por ejemplo vigila.js como servicio systemd de usuario).

Comprueba:
  1) que la unidad systemd --user esté activa
  2) que el log haya sido escrito hace menos de max_log_age_min minutos (si se configura log)

Sin problemas -> no imprime nada (tick silencioso). Con problemas -> imprime la alerta,
y no la repite hasta pasado cooldown_min.

  asist_healthcheck.py            # modo cron
  asist_healthcheck.py --status   # imprime siempre el estado (para pedirlo desde Telegram)
Config: ~/asistente/config/healthcheck.json
"""
import json
import os
import subprocess
import sys
import time

HOME = os.path.expanduser(os.environ.get("ASIST_HOME", "~/asistente"))
CONF = f"{HOME}/config/healthcheck.json"
STATE = f"{HOME}/data/health_state.json"


def unit_state(unit):
    try:
        p = subprocess.run(["systemctl", "--user", "is-active", unit],
                           capture_output=True, text=True, timeout=15)
        return (p.stdout or "").strip() or "desconocido"
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"error({type(e).__name__})"


def main():
    status_mode = "--status" in sys.argv
    cfg = json.load(open(CONF, encoding="utf-8"))
    try:
        st = json.load(open(STATE, encoding="utf-8"))
    except (OSError, ValueError):
        st = {}
    now = time.time()
    out = []

    for c in cfg["units"]:
        if not c.get("enabled", True):
            continue
        problems, info = [], []
        state = unit_state(c["unit"])
        info.append(f"servicio {c['unit']}: {state}")
        if state != "active":
            problems.append(f"el servicio {c['unit']} está '{state}'")
        log = os.path.expanduser(c.get("log", ""))
        if log:
            try:
                age = (now - os.path.getmtime(log)) / 60
                info.append(f"log escrito hace {age:.0f} min")
                if age > c.get("max_log_age_min", 15):
                    problems.append(f"el log no se actualiza hace {age:.0f} min (máx. {c.get('max_log_age_min', 15)})")
            except OSError:
                info.append("log no encontrado")
                problems.append(f"no se encuentra el log {log}")

        key = c["name"]
        s = st.setdefault(key, {})
        if status_mode:
            out.append(f"{c['name']}: " + ("OK" if not problems else "PROBLEMA") + " — " + "; ".join(info))
        elif problems:
            if now - s.get("last_alert", 0) >= c.get("cooldown_min", 60) * 60:
                s["last_alert"] = now
                out.append(f"⚠ {c['name']}: " + "; ".join(problems))
        else:
            s["last_alert"] = 0  # recuperado: la próxima caída avisa de inmediato

    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, "w", encoding="utf-8"))
    if out:
        print("\n".join(out))


if __name__ == "__main__":
    main()

# ── latido (añadido 2026-11-03): prueba de que este job corrió y terminó ──
try:
    import pathlib as _pl
    import sys as _sys
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
    import hb as _hb
    _hb.mark("asist_healthcheck")
except Exception:  # un fallo del latido nunca debe tumbar el job
    pass
