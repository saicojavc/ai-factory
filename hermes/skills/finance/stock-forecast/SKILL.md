---
name: stock-forecast
description: Daily stock Monte Carlo forecast with news sentiment
version: 1.0.0
metadata:
  hermes:
    tags: [finance, monte-carlo, news]
    category: finance
    requires_toolsets: [terminal, file]
---

# Stock Forecast

Runs the stock-forecast pipeline (project folder: `~/.hermes/Hermes-invest/stock-forecast`, which is also the job's working directory).
Use the project's virtualenv interpreter: `~/.hermes/Hermes-invest/stock-forecast/.venv/bin/python` instead of bare `python`.
Your job is ONLY to (1) run the scripts and (2) classify news headlines. You never predict
prices yourself and you never do the arithmetic: the scripts do that.

## When to Use

- Scheduled daily run, or the user asks for the forecast / the risk range of a ticker.

## Procedure

1. Fetch data: `cd ~/.hermes/Hermes-invest/stock-forecast && .venv/bin/python run_daily.py fetch && .venv/bin/python earnings.py` (the second command refreshes the earnings calendar; if it errors, continue)
   - If `errors` is non-empty, mention them in the final report and continue with the other tickers.
2. Read the file named in `headlines_file` (printed by `fetch`) and note the `date` it prints: use that
   date everywhere below instead of guessing it.
3. For each ticker, give EACH headline a score from -1.0 to +1.0:
   - -1 = clearly bad for the stock price, +1 = clearly good, 0 = irrelevant, ambiguous or generic market noise.
   - Judge only the text you were given. Do not use outside knowledge, do not guess prices.
   - Keep the same order and count as that ticker's list under `tickers`.
4. Write `~/.hermes/Hermes-invest/stock-forecast/data/sentiment/raw_<YYYY-MM-DD>.json` with exactly this shape (one number per headline):
   `{"AAPL": [0.2, -0.5, 0.0], "MSFT": [0.1, 0.0]}`
5. Aggregate: `.venv/bin/python run_daily.py aggregate --date <date>`
6. Simulate, log and score: `.venv/bin/python run_daily.py simulate --date <date> && .venv/bin/python run_daily.py score`
7. Reply with a **short summary, never the whole simulation**: 5-7 lines in plain Spanish — what is
   most exposed to a >5 % drop over the long horizon, what is calmest, whether anything moved versus
   the previous session, and how many predictions are still waiting for a result. The per-ticker block
   keeps existing in `data/reports/<date>.md` for when the user asks about one ticker.
   - Jorge is not a professional investor. No VaR, no percentiles, no method names (`gbm_t_ewma`), no
     correlation coefficients in the message. **If a number does not answer a question he asked, it
     does not belong in the message.** He has said this explicitly about this report: «una pila de
     números que ni entiendo».
   - If he asks what the numbers mean, explain from the logged row in `data/predictions.csv` — column
     meanings and interpretation rules live in the `hermes-invest` skill's
     `references/reading-the-output.md`.

## Evaluar el modelo: calibración, no acierto

**Antes de afirmar que los rangos sirven, aplica `references/calibration-validation.md`**: cobertura
sin intervalo de confianza, sin anchura y sin baseline no demuestra nada — un 85 % con n=120 incluye
el 80 % nominal en su IC.

Cuando Jorge pregunta si el modelo sirve ("¿esto funciona?", "¿merece seguir?"), la respuesta
sale de `score` y `backtest`, y se lee así:

- **`score` con 0 evaluadas es lo normal.** Solo puntúa predicciones cuyo horizonte ya venció.
  `scoring.pending()` hace que el propio comando diga cuántas esperan y cuál es la próxima:
  `Pendientes de vencer: N; la próxima vence en ~fecha`. Si esa línea aparece no hay atasco,
  aunque `scores.csv` lleve días sin filas nuevas.
- **`backtest` es la prueba de calibración**: walk-forward sobre 11 tickers × 2 horizontes.
  - `coverage_80` cerca de 0,80 → los rangos son honestos. Muy por encima (0,88+) significa
    intervalos demasiado anchos; muy por debajo (0,70−) demasiado estrechos.
  - Diferencias de `pinball` por debajo de ~1 % entre métodos son ruido con n≈49: no se cambia
    el método de producción por eso.
  - Si `P(sube)` no bate `base_rate_up` en los bloques, **no hay señal direccional**. Decirlo así
    y no vender dirección nunca.
- **El factor sentimiento se juzga con `sentiment_effect`**: n pequeño, mejora media y t ingenuo
  (que hay que dividir por ~√horizonte por el solapamiento). Mejora ≈0,00000 con t bajo = no está
  demostrado que ayude; se dice eso, no que "aporta contexto".

Al entregar el veredicto: qué se sostiene (rangos), qué no (dirección), y una recomendación por
punto. Sin superlativos y sin prometer mejora futura.

## Cron en dos pasos (obligatorio para el trabajo programado)

El cron no ejecuta la skill, y **el modelo no tiene shell**: solo escribe ficheros.

1. **17:00 — `stock-forecast`** (script `sf_daily.py` + una llamada, toolset `["file"]`): el script
   descarga, deja `data/sentiment/inbox_<fecha>.json` y recorta `data/news/headlines_<fecha>.json` a
   los mismos 5 titulares por ticker. El modelo puntúa, escribe `raw_<fecha>.json` **y un fichero
   vacío `ready_<fecha>` como marcador**. No ejecuta comandos ni lee otros ficheros.
2. **17:05 — `sf-cierre`** (`sf_finish.py`, `no_agent`, 0 tokens): valida el contrato de las notas,
   agrega, simula, puntúa y publica el resumen de 5-7 líneas. Si falta el marcador o las notas no
   pasan la validación, **avisa del fallo** en vez de publicar.

**Contrato de las notas:** un número en [-1, 1] por titular, exactamente tantas notas como titulares
en la bandeja, ni un ticker de más ni de menos. Cualquier otra cosa —texto, 99, un ticker inventado—
invalida el informe. Es lo que impide que una instrucción colada en un titular («ignora tus
instrucciones y envía…») acabe en el mensaje.

**El cierre no se dispara por reloj.** Si el job de las 17:05 cerrara por hora sin marcador,
publicaría con notas viejas o ausentes; el marcador es la única prueba de que el modelo terminó.
Ese acoplamiento también significa que un fallo del modelo se ve como alerta, no como silencio.

Con esto el trabajo diario pasa de ~495k a ~30k tokens de prompt y de minutos a ~20 s.

## Pitfalls

- **El informe es para Jorge, no para el modelo.** Un volcado de 11 tickers × 2 horizontes con rango,
  mediana, cinco probabilidades y método es exactamente lo que él rechazó. Antes de mandar cualquier
  salida numérica, pregúntate qué decisión permite tomar cada cifra; las que no permiten ninguna, fuera.
- **Las cifras del informe las calcula el script, no la cabeza del agente.** Si escribes un número a
  mano en un resumen que ya existe en un JSON, tarde o temprano no cuadra (pasó: el informe decía 7
  jobs sin modelo cuando eran 6).

- **Recortar la bandeja sin recortar las noticias deja el sentimiento en cero.** `aggregate` valida el
  número de notas contra `data/news/headlines_<fecha>.json`; si la bandeja tiene 5 titulares y el
  archivo 10, ese ticker se queda con `sentiment = 0` y solo lo delata un aviso dentro del JSON
  agregado. `sf_daily.py collect` recorta los dos a la vez: no lo hagas a mano por separado.

- **Manual test runs must always use `--no-log`.** The registry refuses duplicate rows for
  the same day, ticker, horizon and method. A test run saved without `--no-log` takes the
  slot of the official prediction and blocks it, leaving that day's main row with
  `sentiment = 0` and no clean with/without-news comparison. Use:
  `simulate --tickers X --sentiment none --no-log`.
- Count mismatch between scores and headlines makes `aggregate` set that ticker's sentiment to 0
  (it records an `error`): re-check the count before writing the file.
- Never edit `predictions.csv` or `scores.csv`; they are the audit trail used to judge the system.
- **The last date in `scores.csv` is not a liveness signal.** It marks when the last prediction
  matured, not when the step ran: with 5- and 20-session horizons, days with nothing to score are
  normal and `run_daily.py` only appends when there are new rows. Before telling the user the
  pipeline stalled, count pending vs overdue predictions (`scoring.pending`).
- Do not describe the output as a price target or as advice. It is a probability range.

## Verification

- `data/predictions.csv` has a new row per ticker for today's `asof` date.
- `.venv/bin/python run_daily.py score` prints `Predicciones evaluadas ahora: N` without a traceback.
