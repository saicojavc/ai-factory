---
name: hermes-invest
description: Hermes Invest project - stock forecast pipeline. Use whenever the user says "Hermes Invest", "hermes invest", or asks about the stock forecast project, its commands, or its tickers.
version: 1.0.0
metadata:
  hermes:
    tags: [finance, monte-carlo, news, project]
    category: finance
    requires_toolsets: [terminal, file]
---

# Hermes Invest

This is the user's stock-forecast project, located at
`~/.hermes/Hermes-invest/stock-forecast`. Always use its virtualenv:
`.venv/bin/python` (not bare `python`).

Whenever the user mentions **"Hermes Invest"**, they mean this project. Treat the
rest of their sentence as an instruction about it.

## Commands

The subcommands and their flags are documented in the code itself. To show the
authoritative, always-up-to-date list:

```bash
cd ~/.hermes/Hermes-invest/stock-forecast && .venv/bin/python run_daily.py --help
```

Show that output **only when the user asks about the commands** ("what commands
are there", "how does it work", "what can it do"). Do not paste it into every
answer; otherwise it becomes noise.

What `--help` does NOT tell you is *when* to use each command. That is this table:

| Command | What it does | When the user asks for it |
|---|---|---|
| `fetch` | Downloads historical prices and news, writes `headlines_<date>.json` | "get the data", "update", or before a full manual run |
| `aggregate` | Turns per-headline scores into `sentiment/<date>.json` | Only after scoring headlines yourself |
| `simulate` | Monte Carlo per ticker, logs the prediction, prints the report | "how is X doing", "give me the forecast", "the range" |
| `score` | Evaluates predictions whose horizon has elapsed | "does it work?", "how accurate has it been?" |
| `backtest` | Walk-forward over cached history | "is it calibrated?", "which method is better?" |
| `all` | fetch -> simulate -> score in one shot | "run everything" |

## Following a new ticker

When the user says "start following Ford", "add TSLA", etc.:

1. Read the current list:
   ```bash
   grep '^SF_TICKERS=' ~/.hermes/Hermes-invest/stock-forecast/.env
   ```
2. Resolve the company name to its ticker symbol (Ford -> `F`, Tesla -> `TSLA`).
   If the name is ambiguous (multiple listed companies, foreign listings), ASK
   before guessing. Never invent a symbol.
3. Show the exact change (e.g. `SF_TICKERS=AAPL,MSFT,NVDA` -> `SF_TICKERS=AAPL,MSFT,NVDA,F`)
   and **wait for confirmation** before editing `.env`.
4. Edit **only** that line. Preserve every other line and comment in the file.
   Never rewrite or reorder the file. `SF_TICKERS` must never be left empty.
   `.env` is a secret-bearing file: `read_file` refuses it by design, so do not
   try to read-then-`write_file`. Read the line with `grep`, then change it with
   an **anchored** `sed` on the exact old value, after taking a timestamped copy
   so the edit is reversible:
   ```bash
   cd ~/.hermes/Hermes-invest/stock-forecast
   cp .env .env.bak.$(date +%Y%m%d%H%M%S)
   sed -i 's/^SF_TICKERS=AAPL,MSFT,NVDA$/SF_TICKERS=AAPL,MSFT,NVDA,F/' .env
   grep '^SF_TICKERS=' .env && wc -l < .env   # new list, and the line count is unchanged
   ```
   Build the `s///` from the value `grep` printed — an unanchored or stale pattern
   silently matches nothing and the run then reports on the old list.
5. Run the bootstrap for the new ticker, in this order (the order matters):
   ```bash
   cd ~/.hermes/Hermes-invest/stock-forecast
   .venv/bin/python run_daily.py fetch
   ```
   `fetch` writes ONE headlines file for the whole date, covering every tracked
   ticker. Score **every ticker in that file**, not just the new one (see the
   `stock-forecast` skill), and write all of them into
   `data/sentiment/raw_<date>.json`. `aggregate` needs one score per headline per
   ticker: a file holding only the new ticker sets every other ticker's sentiment
   to 0 with an `error`, and that zero then gets logged as that day's prediction.
   Then:
   ```bash
   .venv/bin/python run_daily.py aggregate --date <date>
   .venv/bin/python run_daily.py simulate --date <date>
   .venv/bin/python run_daily.py score
   ```
   Use the `date` that `fetch` printed, never today's date computed by hand.

Removing a ticker = the same edit in reverse, always with confirmation.

## Explaining a result to the user

When they ask what the numbers mean ("explícame esos datos", "por qué ese rango",
"de dónde sale ese sentimiento") rather than asking for a new run:

- Explain from the logged row in `data/predictions.csv`, not only the five lines
  `simulate` prints — the CSV carries the percentiles and probabilities the report
  omits. Column-by-column meanings and the interpretation rules are in
  `references/reading-the-output.md`.
- Do the drift arithmetic explicitly: `sentiment × SF_MAX_SENTIMENT_DRIFT` per day.
  This is the honest answer to "why did the news barely move it", and it usually
  comes out to cents on the price.
- Check the ticker's own context before explaining a range that looks odd: the
  annualized EWMA sigma (×√252) against 20d and 252d realized vol from
  `data/history/<TICKER>.csv`. A narrow range is usually a calm recent regime,
  not a modelling bug.
- Say when the horizon ends before a known event (earnings): the model has no
  jump/event term, so that risk is simply not in the range.
- Name the `_ctrl` row (sentiment forced to 0) — it is why the audit trail can
  later judge whether the news scoring helps.
- Keep the register: a probability range, never a price target or advice.

## Ad-hoc query without changing the tracked list

For a one-off look at a ticker the user does NOT want to track:

```bash
.venv/bin/python run_daily.py simulate --tickers TSLA --sentiment none --no-log
```

`--no-log` is mandatory here: it keeps the prediction out of `predictions.csv`,
which is the audit trail. Without it every ad-hoc query pollutes the record that
`score` and `backtest` use to judge the system.

## Roadmap: operar con dinero limitado

Existe un plan por fases aprobado por Jorge en `docs/plan-operar-robinhood.pdf`, resumido en
`docs/PLAN.md` (leer el resumen antes de tocar nada de trading). Lo esencial:

- **El modelo propone; un guardián determinista decide; Hermes nunca ejecuta ni cambia
  límites.** Los límites viven en `risk_limits.json`, que solo Jorge edita a mano.
- Fases: 0 cimientos → 1 modo sombra (sin dinero) → 2 paper en Alpaca → 3 semi-autónomo en
  Robinhood con aprobación → 4 autónomo limitado → 5 revisión trimestral contra SPY.
- Ninguna fase se salta: cada una tiene mínimo de sesiones y criterio de paso medible.
- Reglas duras de código: broker por defecto `paper`; Robinhood exige `SF_LIVE_CONFIRM=yes`;
  idempotencia `ticker|fecha|lado`; dato faltante o viejo ⇒ no operar y alertar; ningún código
  escribe en `risk_limits.json`.
- Antes de la fase 3 hay que verificar en la documentación oficial de Robinhood si un script no
  interactivo puede mantener la sesión del MCP, y si la cuenta es elegible para Agentic Trading.

Estado del criterio de fase 0 (comprobado el 2026-11-02): 77 predicciones evaluadas (mínimo 30),
cobertura del intervalo del 80 % = 85 % (dentro de 70-90 %), cron sin fallos de lunes a viernes.
Pendiente de Jorge: revocar el token viejo de Telegram antes de la fase 3.

## Panel web y servicio

El panel (`run_daily.py serve`) escucha en `127.0.0.1` sin token y **exige `SF_PORTFOLIO_TOKEN`
en cuanto se enlaza a `0.0.0.0`**. Cómo se presenta el token, cómo se instala como servicio de
usuario, qué hacer cuando systemd se queda en `activating`, y cómo leer la puerta de la Fase 0
(`tools/phase0_check.py`): `references/panel-and-deploy.md`.

## Libro de operación (fase 1, modo sombra)

Instalado en `trading/` + `trade.py`. No hay broker real: `--broker paper` rellena las órdenes
con la vela siguiente del histórico, sin red. Comandos:

```bash
trade.py status | preview | daily | report | check-brief | kill [--liquidate] | unkill | gate 1
```

- **Límites**: `risk_limits.json`, solo lectura (444), lo edita Jorge a mano. Si falta o es
  inválido, `trade.py` no opera (exit 3). Claves desconocidas también son error: un typo no debe
  dejar el sistema sin límite.
- **Guardián** (`trading/guardian.py`): universo, tamaño por orden y posición, efectivo mínimo,
  pérdida diaria, rotación, órdenes/día, wash sale (30 días), ida y vuelta el mismo día,
  resultados en ventana, datos viejos y precio anómalo. Los vetos son el sistema funcionando.
- **Kill switch**: `data/KILL`. Bloquea toda orden nueva salvo la liquidación. Lo quita solo
  Jorge con `unkill`.
- **Automatización**: `trade-daily.timer` a las 17:20 L-V (determinista, sin LLM) y el cron
  `libro-1730` que solo redacta el informe con la skill `stock-trading-report`.
- **Criterio de fase 1 → 2**: `trade.py gate 1` — 40 días registrados, 0 órdenes sin guardián,
  0 errores de envío/cuadre, caída dentro del límite y rendimiento ≥ SPY escalado a la misma
  volatilidad.

Pitfall: las unidades systemd del paquete traen `ExecStart=/usr/bin/env python3`, que es el
Python del sistema y no tiene pandas. Hay que apuntarlas al python del venv del proyecto.

## Pitfalls

- **Un control de seguridad documentado no está implementado por estar documentado.** Antes de
  habilitar un servicio que enlaza `0.0.0.0`, busca en el código quién comprueba la credencial:
  un README que promete token y un `server.py` que no lo menciona dejan el panel abierto a toda
  la red. Si falta, impleméntalo (comparación en tiempo constante) y añade una prueba de 401.
- Un servicio de usuario que se queda en `activating (auto-restart)` con exit 1 es casi siempre
  **puerto ocupado por una instancia vieja**, no un error de tu código: `ss -ltnp | grep <puerto>`
  y comprueba `/proc/<pid>/cmdline`. Esa instancia vieja suele ser además la que sirve sin token.
- `ExecStart` con `python3` a secas usa el intérprete del sistema, sin pandas: el servicio muere
  en bucle. Va la ruta absoluta del `.venv`.
- `--tickers` only affects that one run. The cron job uses `SF_TICKERS` from
  `.env`, so a change there affects every future run.
- `aggregate` requires one score per headline per ticker. A count mismatch sets
  that ticker's sentiment to 0 and records an `error`.
- The sentiment drift is capped by `SF_MAX_SENTIMENT_DRIFT` (0.0005/day by
  default), so good news moves the price very little. Say so if the user expects
  a big move from sentiment.
- `.env` cannot be read with `read_file` (secret-bearing guard). `grep` the line
  and use anchored `sed` after a `cp .env .env.bak.$(date +%Y%m%d%H%M%S)` copy —
  never rewrite the file from memory, it also holds the API keys.
- El hueco de evaluación: `scores.csv` guarda la fecha de la **última evaluación**, no la de la
  última ejecución. Que el archivo tenga una fecha vieja no significa que el cron esté parado:
  cruza las predicciones sin scorear con su horizonte antes de anunciar un parón. `score`
  ahora imprime cuántas quedan pendientes y cuándo vence la próxima.
- Nunca juicio de dirección: el backtest walk-forward muestra que P(sube) no bate la tasa base
  en ninguno de los 22 bloques ticker × horizonte, y la diferencia de pinball entre métodos es
  del 0,7 % (ruido). El valor del sistema es el rango calibrado, no adivinar.
- `data/sentiment/` can be empty or missing `raw_<date>.json` on the first run of
  a day; `write_file` creates the directory, there is nothing to read first.
- Rate limits: `SF_TWELVEDATA_SLEEP_S=8` means ~8 calls/min, roughly one call per
  ticker. Ten tickers take ~80 seconds to fetch.
- `simulate` on a ticker without cached history prints "sin historial
  suficiente". Run `fetch` first.
- Never run `fetch`/`simulate` during the session (before 4 pm New York): the
  provider returns the current day's bar in progress (volume ~2-4% of the
  20-day median) and `s0` becomes an intraday price. If a ticker must be
  bootstrapped mid-session, drop that last row from `data/history/<T>.csv`
  (keep a backup) so the run uses the last complete close, then say so; the
  17:00 cron refetches the complete bar anyway.
- Index symbols are not on the free Twelve Data plan: `^GSPC` is invalid and
  `SPX` needs Pro/Venture. Use the ETF `SPY` as the S&P 500 proxy (Finnhub news
  works for it, unlike the index). Private companies (SpaceX) have no ticker at
  all — ask the user which listed proxy they want, never invent a symbol.
- Resolve an unfamiliar symbol with `https://api.twelvedata.com/symbol_search`
  instead of guessing suffixes: Madrid listings are the bare symbol on BME
  (`IDR` = Indra Sistemas, not `IDR.MC`), and Japanese/European-listed ETFs
  (`1330`, `SXRT`, `CSX5`) are premium on the free plan — the US-listed ETF is
  the only usable proxy (`EWJ`, `FEZ`).
- Finnhub `company-news` has no coverage for non-US listings: a BME ticker
  returns 0 headlines, so `aggregate` ends with score 0, n=0, confidence 0. That
  is correct output, not an error — no control row is logged because sentiment
  is 0. Say so instead of pretending the ticker has a news factor.

## Verification

- After adding a ticker: `grep '^SF_TICKERS=' .env` shows the new list.
- `data/predictions.csv` has one new row per tracked ticker for today's `asof`.

## El reloj del sistema no es la fecha de los datos

El shell de esta máquina puede ir por detrás de los datos: `date` ha marcado 2026-10-22 mientras
`data/history` y `predictions.csv` ya tenían 2026-10-30, y `date -u` daba otra fecha distinta.
Regla: **fiarse de las fechas de los propios datos**, no de `date`. Tras `portfolio.py brief`,
comprobar `facts["asof"]` antes de escribir el informe y usar ese valor en el texto.
