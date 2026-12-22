# ¿Sirve el modelo? Cobertura no es calibración

Cómo se demuestra (y cómo no) que un pronóstico probabilístico aporta algo. Sirve para los rangos de
Hermes Invest y para cualquier modelo que devuelva intervalos.

## Los cuatro errores que invalidan la prueba

1. **Citar cobertura sin intervalo de confianza.** Una cobertura del 85 % con n=120 tiene IC de
   Wilson al 95 % de ~77-90 %: incluye el 80 % nominal, así que no distingue «calibrado» de
   «sobrecubierto». Con n=120 no se puede afirmar calibración; se puede afirmar «compatible con».
   Wilson, no normal: con proporciones cerca de 0 o 1 el IC normal miente.
2. **Contar observaciones dependientes como independientes.** 11 tickers en la misma fecha comparten
   el mismo día de mercado, y horizontes de 20 sesiones que se solapan están autocorrelacionados. La
   muestra efectiva es mucho menor que el número de filas. Se dice «n filas, m fechas independientes»
   y se decide con m.
3. **Mirar solo cobertura y no anchura.** Un intervalo enorme cubre siempre. Cobertura sin anchura no
   dice nada: hay que reportar el ancho medio relativo al precio.
4. **No tener baseline.** Si una volatilidad histórica simple (EWMA) da la misma cobertura con rangos
   iguales o más estrechos, el Monte Carlo no aporta y sobra complejidad.

## Métricas que sí deciden

- **Cobertura** por ticker, por horizonte y por mes — no solo agregada. Un agregado al 85 % puede
  esconder un ticker al 60 %.
- **Anchura media** del intervalo (en % del precio de entrada).
- **Interval score de Winkler** (α = 0,2 para el 80 %):

  ```
  IS = (u - l) + (2/α)·(l - y)·1[y < l] + (2/α)·(y - u)·1[y > u]
  ```

  Menor es mejor. Penaliza fallar **y** ensanchar: es la métrica que impide «arreglar» la cobertura
  inflando el rango.
- **Incertidumbre del score**: bootstrap **por bloques de fecha**, no por predicción suelta. Remuestrear
  predicciones individuales rompe la dependencia y produce IC demasiado estrechos (falsa confianza).

## Baselines mínimos (mismas fechas, tickers y horizonte)

1. **EWMA-lognormal**: sigma EWMA del histórico, cuantiles lognormales al horizonte. Dos líneas de
   código y es el rival honesto.
2. **Percentiles empíricos**: cuantiles 10/90 de los retornos históricos a N días.

Si el modelo no bate al baseline en interval score con IC que no cruce cero, no hay mejora: se dice
así y se deja de tocar el método.

## Pre-registro (lo que separa análisis de autoengaño)

Antes de mirar resultados, escribir un fichero con fecha: qué métrica decide, qué umbral, sobre qué
muestra mínima, y qué cuenta como «insuficiente». Ejemplo:

> «Pasa si bate al EWMA en interval score con IC bootstrap (bloques de fecha) que no cruce 0, con
> cobertura entre 75 y 85 % y al menos 40 fechas independientes. Si no hay 40 fechas, el veredicto es
> “muestra insuficiente”, no “pasa”.»

El script que genera el backtest escribe el veredicto leyendo ese fichero. Si el criterio se redacta
después de ver los números, no vale.

**Lo firma el dueño, no el agente que lo evalúa.** Escribir el umbral y evaluarlo con la misma mano
convierte el criterio en una descripción del resultado. El agente propone los números y su
razonamiento; el dueño los aprueba con fecha antes de que se calcule nada, y el histórico ya visto se
trata como exploratorio: la confirmación son predicciones nuevas a partir de ese commit.

## Cómo se calcula hoy (receta que funciona)

`run_daily.py score` no solo puntúa: imprime ya la tabla agregada (`coverage_80`, `coverage_90`,
`pinball`, `brier_up`) y la línea `Pendientes de vencer: N; la próxima vence en ~fecha`. **0
evaluadas hoy es normal** — solo puntúa lo que venció.

Para el veredicto hacen falta tres números que el comando no da juntos: IC de Wilson, fechas
independientes y cobertura por horizonte. Se sacan de `data/scores.csv`:

```python
import pandas as pd, math
s = pd.read_csv("data/scores.csv")
s = s[s.method == "gbm_t_ewma"]          # solo producción, no el control

def wilson(k, n, z=1.96):
    ph = k/n; d = 1 + z*z/n
    c = (ph + z*z/(2*n))/d
    h = z*math.sqrt(ph*(1-ph)/n + z*z/(4*n*n))/d
    return ph, c-h, c+h

for h in sorted(s.horizon_days.unique()):
    d = s[s.horizon_days == h]
    print(h, len(d), d["asof"].nunique(), wilson(d.in_80.sum(), len(d)))
```

- **`s.asof` no existe como columna usable**: `asof` es un método de `DataFrame` y devuelve la
  función, no los valores (`AttributeError: 'function' object has no attribute 'nunique'`). Usar
  `s["asof"]` siempre.
- La anchura se mide sobre `predictions.csv`: `(q90 - q10) / s0`.
- **El agregado manda sobre el «dentro del ruido» por ticker.** El backtest imprime «dentro del
  ruido estadístico esperado» ticker a ticker aunque el total esté muy por debajo de lo nominal:
  con n grande el IC del agregado excluye el 80 % y eso es el veredicto. El backtest es la prueba
  de calibración del método; `score` es el resultado real del sistema.
- **Si la cobertura está por debajo de lo nominal, las colas están subestimadas, no infladas.** Un
  rango demasiado estrecho da menos masa a los extremos, así que `prob_drop_5pct` se queda corto: hay
  que decirlo así al usuario. Y el fallo no es uniforme — los valores volátiles incumplen mucho más
  que los tranquilos, así que ordenar por probabilidad de caída mezcla dos calibraciones distintas.
- **Un horizonte con pocas fechas independientes se declara «muestra insuficiente»**, no «no
  calibrado»: 5 fechas a 20 sesiones no llegan al mínimo de pre-registro aunque las 21 de 5 sesiones
  vayan en la misma dirección.

## Integridad del registro

- **Explicar las que faltan.** «328 registradas, 120 evaluadas» necesita tabla de motivos (horizonte
  sin vencer, datos ausentes). Si alguna se descartó mirando el resultado, es sesgo y se corrige.
- **Predicciones append-only** con hash del input y del código en el momento de crearlas. Una
  predicción pasada no se reescribe nunca.
- Un control sin la variable en estudio (`_ctrl` con sentimiento 0) permite medir después si esa
  variable aportó algo; sin par, la comparación no existe.
