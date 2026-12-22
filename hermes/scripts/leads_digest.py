#!/usr/bin/env python3
"""Informe de leads del chat del portfolio.

Lee los leads del Worker (KV), compara con lo ya avisado y manda por Telegram
solo los nuevos. Sin modelo, sin tokens: una llamada HTTP y otra a la API de
Telegram.

Estado: ~/.hermes/state/portfolio-leads.json  {"avisados": ["2026-12-07T18:35:50.246Z", ...]}
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERMES = Path.home() / ".hermes"
WORKER = "https://portfolio-chat.saicojavc.workers.dev"
STATE = HERMES / "state" / "portfolio-leads.json"


def env_file(path):
    datos = {}
    if not path.exists():
        return datos
    for linea in path.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        k, v = linea.split("=", 1)
        datos[k.strip()] = v.strip().strip('"').strip("'")
    return datos


def pide(url, headers=None, data=None, timeout=30):
    # Cloudflare corta el User-Agent por defecto de urllib con un 403.
    h = {"User-Agent": "PortfolioLeads/1.0"}
    h.update(headers or {})
    req = urllib.request.Request(url, headers=h, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def telegram(texto, token, chat):
    payload = json.dumps({
        "chat_id": chat,
        "text": texto,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }).encode()
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=payload,
        headers={"content-type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode()).get("ok", False)


def main():
    admin = env_file(HERMES / "portfolio-chat-admin.env").get("ADMIN_TOKEN")
    entorno = env_file(HERMES / ".env")
    bot = entorno.get("TELEGRAM_BOT_TOKEN") or os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = entorno.get("TELEGRAM_HOME_CHANNEL") or os.environ.get("TELEGRAM_HOME_CHANNEL")

    if not admin:
        print("falta ADMIN_TOKEN en ~/.hermes/portfolio-chat-admin.env")
        return 1
    if not (bot and chat):
        print("faltan TELEGRAM_BOT_TOKEN o TELEGRAM_HOME_CHANNEL")
        return 1

    try:
        datos = pide(f"{WORKER}/api/leads", {"x-admin-token": admin})
    except urllib.error.URLError as e:
        print(f"worker inaccesible: {e}")
        return 1

    leads = datos.get("leads", [])
    STATE.parent.mkdir(parents=True, exist_ok=True)
    previo = json.loads(STATE.read_text()) if STATE.exists() else {"avisados": []}
    vistos = set(previo.get("avisados", []))
    nuevos = [l for l in leads if l.get("at") and l["at"] not in vistos]

    if not nuevos:
        print(f"sin leads nuevos (total {len(leads)})")
        return 0

    lineas = [f"<b>{len(nuevos)} lead(s) nuevo(s)</b> en el chat del portfolio"]
    for l in sorted(nuevos, key=lambda x: x.get("at", "")):
        cuando = datetime.fromisoformat(l["at"].replace("Z", "+00:00")).astimezone(timezone.utc)
        lineas.append(
            "\n".join([
                f"\n<b>{l.get('name','?')}</b> · {l.get('email','?')}",
                f"Empresa: {l.get('company') or '—'}",
                f"Necesita: {l.get('need') or '—'}",
                f"Plazo: {l.get('timeline') or '—'}",
                f"Idioma: {l.get('lang','?')} · {cuando:%Y-%m-%d %H:%M} UTC",
            ])
        )
    lineas.append("\nDetalle completo: curl -s %s/api/leads -H \"x-admin-token: …\"" % WORKER)

    if telegram("\n".join(lineas), bot, chat):
        previo["avisados"] = list(vistos | {l["at"] for l in nuevos})
        STATE.write_text(json.dumps(previo, indent=2))
        print(f"avisados {len(nuevos)} lead(s)")
        return 0
    print("telegram rechazó el mensaje")
    return 1


if __name__ == "__main__":
    sys.exit(main())
