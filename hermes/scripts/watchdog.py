#!/usr/bin/env python3
"""Vigilante de latidos con calendario, no con márgenes fijos.

Un margen fijo da falsas alarmas: el job de acciones corre L-V a las 17:00 y un margen de 60 h
saltaría el lunes a las 05:00, antes de que le toque. Aquí se calcula la **última ejecución
esperada** desde el calendario del job y solo se avisa si esa ejecución no dejó latido.

  watchdog.py            # imprime alerta si falta latido; callado si todo va bien
  watchdog.py --notify   # además la envía por la API de Telegram, sin pasar por Hermes
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys
import urllib.parse
import urllib.request

HERMES = pathlib.Path.home() / ".hermes"
STATE = HERMES / "state/heartbeats.json"
PANIC = HERMES / "state/panic.json"

# calendario por job (hora local): days 0=lunes … 6=domingo
JOBS = {
    "sf_daily":   {"days": [0, 1, 2, 3, 4], "hour": 17, "minute": 0},
    "pf_report":  {"days": [0, 1, 2, 3, 4], "hour": 17, "minute": 10},
    "tr_report":  {"days": [0, 1, 2, 3, 4], "hour": 17, "minute": 30},
    "sa_audit":   {"days": [0, 1, 2, 3, 4, 5, 6], "hour": 6, "minute": 30},
    "ir_collect": {"days": [0], "hour": 8, "minute": 0},
    "asist_news": {"days": [0, 1, 2, 3, 4, 5, 6], "hour": 9, "minute": 0},
    "asist_jobs": {"days": [0, 1, 2, 3, 4], "hour": 9, "minute": 10},
    "asist_vault_week": {"days": [6], "hour": 18, "minute": 0},
    "asist_backup": {"days": [0, 1, 2, 3, 4, 5, 6], "hour": 23, "minute": 0},
    "asist_watch": {"every_min": 10},
    "asist_healthcheck": {"every_min": 10},
}


def last_expected(now: dt.datetime, spec: dict) -> dt.datetime:
    if "every_min" in spec:                     # jobs de intervalo corto
        paso = spec["every_min"]
        return now.replace(minute=now.minute - now.minute % paso, second=0, microsecond=0)
    for back in range(0, 15):
        dia = (now - dt.timedelta(days=back)).date()
        if dia.weekday() not in spec["days"]:
            continue
        slot = dt.datetime.combine(dia, dt.time(spec["hour"], spec["minute"]))
        if slot <= now:
            return slot
    return now - dt.timedelta(days=15)


def telegram(texto: str) -> bool:
    """Envío directo, sin Hermes: si el planificador muere, este camino sigue vivo."""
    env = HERMES / ".env"
    tok, candidatos = "", []
    if env.exists():
        for line in env.read_text(errors="ignore").splitlines():
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                tok = line.split("=", 1)[1].strip()
            elif line.startswith("TELEGRAM_HOME_CHANNEL="):
                candidatos.append(line.split("=", 1)[1].strip())
            elif line.startswith("TELEGRAM_ALLOWED_USERS="):
                candidatos += [x.strip() for x in line.split("=", 1)[1].split(",")]
    candidatos = [c for c in candidatos if c]
    if not tok or not candidatos:
        return False
    for chat in candidatos:
        data = urllib.parse.urlencode({"chat_id": chat, "text": texto[:3900]}).encode()
        try:
            with urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage",
                                        data=data, timeout=20) as r:
                if r.status == 200:
                    return True
        except Exception:
            continue
    return False


def main() -> int:
    simulado = None
    if "--simulate" in sys.argv:
        # quita un latido, comprueba que salta la alerta y lo deja como estaba
        idx = sys.argv.index("--simulate")
        simulado = sys.argv[idx + 1] if len(sys.argv) > idx + 1 else "pf_report"
        try:
            respaldo = STATE.read_text()
            data = json.loads(respaldo)
            data.pop(simulado, None)
            STATE.write_text(json.dumps(data, indent=1))
            print(f"[simulacro] latido de {simulado} retirado temporalmente\n")
        except Exception as exc:
            print(f"no pude simular: {exc}")
            return 2
        sys.argv.append("--notify")

    if "--test" in sys.argv:
        ok = telegram("✅ Prueba del vigilante: este mensaje sale por la API de Telegram "
                      "directamente, sin pasar por Hermes ni por su planificador.")
        print("envío OK" if ok else "FALLO el envío: revisa TELEGRAM_BOT_TOKEN y el chat id en .env")
        return 0
    ahora = dt.datetime.now()
    try:
        data = json.loads(STATE.read_text()) if STATE.exists() else {}
    except ValueError:
        msg = "ALERTA: state/heartbeats.json corrupto; no puedo comprobar los latidos."
        print(msg)
        if "--notify" in sys.argv:
            telegram(msg)
        return 0

    problemas: list[str] = []

    if PANIC.exists():
        try:
            st = json.loads(PANIC.read_text())
            desde = dt.datetime.fromisoformat(st.get("paused_at"))
            horas = (ahora - desde).total_seconds() / 3600
            if horas <= 12:
                print(f"_(pausa de pánico activa desde hace {horas:.1f} h: no evalúo latidos)_")
                return 0
            problemas.append(f"pausa de pánico activa desde hace {horas:.0f} h "
                             f"({len(st.get('jobs', []))} jobs). ¿Se te olvidó reanudar?")
        except (ValueError, TypeError):
            problemas.append("state/panic.json ilegible: no sé si la pausa fue intencionada")

    for job, spec in JOBS.items():
        slot = last_expected(ahora, spec)
        reg = data.get(job) or {}
        sello = reg.get("last_ok")
        if not sello:
            problemas.append(f"{job}: nunca ha latido (esperado desde {slot:%d-%b %H:%M})")
            continue
        try:
            t = dt.datetime.fromisoformat(sello)
            if t.tzinfo is not None:
                t = t.astimezone().replace(tzinfo=None)   # el latido se guarda en UTC
        except ValueError:
            problemas.append(f"{job}: sello ilegible ({sello})")
            continue
        if t < slot - dt.timedelta(minutes=30):
            retraso = (ahora - slot).total_seconds() / 3600
            problemas.append(f"{job}: la ejecución de {slot:%d-%b %H:%M} no dejó latido "
                             f"(van {retraso:.0f} h)")
        elif reg.get("last") == "fail":
            problemas.append(f"{job}: último latido marcado como FALLO "
                             f"({reg.get('detail', '')})")

    if not problemas:
        return 0

    if simulado:
        texto = (f"⚠️ Vigilante de latidos (SIMULACRO sobre `{simulado}`)\n"
                 "Este es un aviso de prueba del vigilante: el latido se ha retirado a propósito "
                 "y se restaura al terminar.\n\n") + "\n".join(f"- {p}" for p in problemas)
        print(texto)
        ok = telegram(texto)
        STATE.write_text(respaldo)
        print(f"\n[simulacro] latido de {simulado} restaurado · envío "
              f"{'OK' if ok else 'FALLIDO'}")
        return 0

    texto = "⚠️ Vigilante de latidos\n" + "\n".join(f"- {p}" for p in problemas)
    texto += ("\n\nComprueba `hermes cron list` y ~/.hermes/cron/. Si el job corre pero no late, "
              "el script falla antes de escribir el latido.")
    print(texto)
    if "--notify" in sys.argv:
        print("\n_enviado a Telegram_" if telegram(texto) else "\n_no pude enviar a Telegram_")
    return 0


if __name__ == "__main__":
    sys.exit(main())
