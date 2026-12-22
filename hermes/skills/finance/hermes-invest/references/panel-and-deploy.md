# Panel web y despliegue como servicio

## Autenticación del panel

`run_daily.py serve` escucha en `127.0.0.1` por defecto (sin token, solo ese equipo). En cuanto se
enlaza a `0.0.0.0` **exige token**: `SF_PORTFOLIO_TOKEN` del `.env`.

- Tres formas de presentarlo: `/?token=...` (la primera visita deja cookie `panel_token`),
  cabecera `X-Panel-Token`, o la cookie ya guardada. Comparación con `secrets.compare_digest`.
- `/healthz` queda abierto para poder sondear el servicio sin clave.
- Si se pide `0.0.0.0` y no hay token, `serve()` aborta: falla cerrado, no arranca un panel mudo
  a la red.
- El PUT de cartera pasa por la misma comprobación.

Verificación rápida (sin imprimir el token):

```bash
cd ~/.hermes/Hermes-invest/stock-forecast
TOKEN=$(grep '^SF_PORTFOLIO_TOKEN=' .env | cut -d= -f2)
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8765/                 # 401
curl -s -o /dev/null -w "%{http_code}\n" "http://127.0.0.1:8765/?token=$TOKEN" # 200
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8765/healthz          # 200
```

## Servicio de usuario (systemd)

El unit está en `deploy/stock-forecast-panel.service`. Dos cosas que el paquete original traía mal
y que hay que mantener:

1. **`ExecStart` con el python del venv, no el del sistema.** `python3` a secas no tiene pandas y
   el servicio muere en bucle. Ruta correcta:
   `~/.hermes/Hermes-invest/stock-forecast/.venv/bin/python`.
2. **`WorkingDirectory` es la carpeta del proyecto**, porque `config.py` carga el `.env` por ruta
   relativa al proyecto; con otro `workdir` el panel arranca sin token y sin tickers.

Instalación:

```bash
cd ~/.hermes/Hermes-invest/stock-forecast
sed "s#__PROJECT__#$PWD#" deploy/stock-forecast-panel.service \
  > ~/.config/systemd/user/stock-forecast-panel.service
systemctl --user daemon-reload && systemctl --user enable --now stock-forecast-panel
systemctl --user is-active stock-forecast-panel      # debe decir active, no activating
journalctl --user -u stock-forecast-panel -n 20 --no-pager   # si falla, aquí está el motivo
```

## Un servicio que se queda en `activating (auto-restart)`

Casi siempre es **`Address already in use`**: una instancia anterior lanzada a mano sigue
ocupando el puerto. El síntoma engaña porque systemd reintenta en bucle y `is-active` devuelve
`activating`.

```bash
ss -ltnp | grep 8765

tr '\0' ' ' < /proc/<pid>/cmdline   # ¿es el panel? ¿desde cuándo?
ps -o lstart= -p <pid>
kill <pid> && sleep 2 && systemctl --user restart stock-forecast-panel
```

Comprobar la fecha de arranque importa: una instancia vieja puede estar sirviendo el panel **sin
el token** implementado después, y esa es la que responde si el servicio nuevo no arranca.

## Puerta de la Fase 0

`tools/phase0_check.py` (solo lectura) imprime una tabla y devuelve 0 solo si todo cumple:
≥30 predicciones evaluadas (los `*_ctrl` no cuentan), cobertura del rango 80 % entre 70 y 90 %,
20 días hábiles seguidos con informe en `data/reports/<fecha>.md`, `.env` en 600 y token definido.

`tools/predictions_audit.py list|drop` revisa y, con `--yes`, borra filas concretas de
`predictions.csv` dejando copia `.bak-<fecha>`. Sin `--yes` solo simula.

La racha de 20 días es la única condición que no se puede acelerar: si el cron diario no ha
fallado, se cumple sola con el calendario. No inventes un atajo ni des por buena la fase con
menos días.
