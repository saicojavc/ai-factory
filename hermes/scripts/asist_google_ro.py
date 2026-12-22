#!/usr/bin/env python3
"""Agenda y correo de Google en SOLO LECTURA.

Usa únicamente los alcances gmail.readonly y calendar.readonly: aunque el modelo
quisiera, este token NO puede enviar, borrar ni crear nada.

Requiere el venv (google-api-python-client, google-auth-oauthlib). Se ejecuta con
el intérprete del venv: ~/asistente/venv/bin/python

  asist_google_ro.py auth     # autorización inicial (abre el navegador, una sola vez)
  asist_google_ro.py brief    # agenda de hoy + 3 días y correos sin leer relevantes (por defecto)
  asist_google_ro.py agenda
  asist_google_ro.py mail
"""
import os
import sys
from datetime import datetime, timedelta

HOME = os.path.expanduser(os.environ.get("ASIST_HOME", "~/asistente"))
SECRETS = f"{HOME}/secrets"
CLIENT = f"{SECRETS}/google_client_secret.json"
TOKEN = f"{SECRETS}/google_readonly_token.json"
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar.readonly",
]
MAIL_QUERY = os.environ.get("ASIST_MAIL_QUERY", "is:unread newer_than:1d -category:promotions -category:social -category:forums")


def creds():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    if not os.path.exists(TOKEN):
        sys.exit("Falta autorizar. Ejecuta: ~/asistente/venv/bin/python ~/.hermes/scripts/asist_google_ro.py auth")
    c = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    if not c.valid:
        if c.expired and c.refresh_token:
            try:
                c.refresh(Request())
            except Exception as e:  # noqa: BLE001
                sys.exit(f"El token ya no sirve ({type(e).__name__}); vuelve a ejecutar 'auth'.")
            with open(TOKEN, "w") as f:
                f.write(c.to_json())
            os.chmod(TOKEN, 0o600)
        else:
            sys.exit("Token inválido; vuelve a ejecutar 'auth'.")
    return c


def do_auth():
    from google_auth_oauthlib.flow import InstalledAppFlow

    if not os.path.exists(CLIENT):
        sys.exit(f"Falta {CLIENT} (el JSON de cliente OAuth tipo 'Aplicación de escritorio').")
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT, SCOPES)
    c = flow.run_local_server(port=0)
    os.makedirs(SECRETS, exist_ok=True)
    with open(TOKEN, "w") as f:
        f.write(c.to_json())
    os.chmod(TOKEN, 0o600)
    print("Autorizado. Token guardado con permisos 600.")


def agenda(c):
    from googleapiclient.discovery import build

    svc = build("calendar", "v3", credentials=c, cache_discovery=False)
    now = datetime.now().astimezone()
    end = (now + timedelta(days=3)).replace(hour=23, minute=59, second=0, microsecond=0)
    ev = svc.events().list(calendarId="primary", timeMin=now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat(),
                           timeMax=end.isoformat(), singleEvents=True, orderBy="startTime",
                           maxResults=40).execute().get("items", [])
    print("AGENDA (hoy y próximos 3 días)")
    if not ev:
        print("- sin eventos")
    for e in ev:
        s = e["start"].get("dateTime") or e["start"].get("date")
        print(f"- {s[:16].replace('T', ' ')} | {e.get('summary', '(sin título)')}" + (f" @ {e['location']}" if e.get("location") else ""))


def mail(c):
    from googleapiclient.discovery import build

    svc = build("gmail", "v1", credentials=c, cache_discovery=False)
    ids = svc.users().messages().list(userId="me", q=MAIL_QUERY, maxResults=25).execute().get("messages", [])
    print(f"CORREOS SIN LEER RELEVANTES ({len(ids)}) — consulta: {MAIL_QUERY}")
    for m in ids:
        d = svc.users().messages().get(userId="me", id=m["id"], format="metadata",
                                       metadataHeaders=["From", "Subject", "Date"]).execute()
        h = {x["name"]: x["value"] for x in d["payload"].get("headers", [])}
        print(f"- De: {h.get('From', '?')[:60]} | Asunto: {h.get('Subject', '(sin asunto)')[:90]}")
        print(f"  {d.get('snippet', '')[:160]}")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "brief"
    if cmd == "auth":
        return do_auth()
    c = creds()
    if cmd in ("brief", "agenda"):
        agenda(c)
    if cmd in ("brief", "mail"):
        if cmd == "brief":
            print()
        mail(c)
    if cmd not in ("brief", "agenda", "mail"):
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
