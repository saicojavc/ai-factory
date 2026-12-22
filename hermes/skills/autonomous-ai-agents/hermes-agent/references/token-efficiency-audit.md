# Auditar el gasto de tokens y la latencia de Hermes

Sirve cuando Jorge pregunta «¿en qué se va el token?», «¿cómo te haces más eficiente?» o cuando una
sesión se vuelve lenta y hay que saber si es el contexto, las herramientas o un cron.

## 1. De dónde salen los números

| Fuente | Qué contiene |
|---|---|
| `~/.hermes/state.db` | SQLite canónico. `session_model_usage` (session_id, model, `api_call_count`, `input_tokens`, `output_tokens`, `cache_read_tokens`), `messages` (rol, contenido, `token_count`), `sessions`, `system_prompts` |
| `~/.hermes/cron/usage_audit.jsonl` | Una línea por ejecución de cron: `job_id`, `prompt_tokens`, `completion_tokens`, `duration_ms`, `model` |
| `~/.hermes/cron/jobs.json` | Definición de los trabajos: `schedule`, `prompt`, `script` |
| `~/.hermes/skills/**/SKILL.md` | Coste fijo: la suma de las líneas `description:` se inyecta en **cada** llamada |
| `~/.hermes/memories/{MEMORY,USER}.md` | Coste fijo: se inyecta en cada llamada, con tope en `memory.memory_char_limit` |

```python
import sqlite3, json, pathlib, collections
c = sqlite3.connect("/home/jorge/.hermes/state.db")
for row in c.execute("""select session_id, model, api_call_count, input_tokens, output_tokens,
                              cache_read_tokens from session_model_usage
                       order by input_tokens desc limit 10"""):
    print(row)

rows = [json.loads(l) for l in pathlib.Path("/home/jorge/.hermes/cron/usage_audit.jsonl").read_text().splitlines() if l.strip()]
by_job = collections.defaultdict(lambda: [0, 0])
for r in rows:
    by_job[r["job_id"]][0] += 1
    by_job[r["job_id"]][1] += r.get("prompt_tokens") or 0
print(sorted(by_job.items(), key=lambda kv: -kv[1][1])[:5])
```

## 2. Cómo se lee el resultado

- **`cache_read_tokens` ≫ `input_tokens`** (lo normal: 100-1000×): el contexto se relee de caché.
  Entonces el volumen **no** es el problema de factura; lo es de **latencia** y de **pérdida de
  detalle al compactar**. No optimices por precio, optimiza por número de llamadas.
- **Ratio `messages` de rol `tool` vs `assistant`** (chars): mide cuánto pesa lo que el agente lee
  frente a lo que escribe. Si es 10:1 o más, el coste está en los resultados de herramientas, no en
  la prosa de las respuestas.
- **Cron con media de prompt > 100k por ejecución** = trabajo programado agéntico, y es un error de
  diseño, no una fatalidad. Un informe recurrente debe ser **script que recolecta + una sola
  llamada que redacta**. Medido en esta máquina: un cron «run the skill and send me the result»
  promediaba ~500k de prompt por corrida; el mismo informe con script previo baja a ~20k.

## 3. La regla de diseño para cron

1. Un `script` configurado en el job recoge datos, los recorta y escribe un resumen pequeño en disco.
2. El prompt le pide **leer ese resumen y redactar**, no investigar.
3. Si un cron necesita 40 turnos, está mal diseñado: cámbialo, no le subas el `max_turns`.
4. Los jobs de vigilancia (cada 10 min) deben ser `script` sin modelo: coste cero.

## 4. Palancas de configuración

```bash
hermes config get compression.proactive_prune_min_result_chars   # poda de resultados grandes
hermes config set compression.proactive_prune_min_result_chars 5000
hermes config get compression.threshold            # fracción del contexto antes de compactar
hermes config get compression.protect_last_n       # mensajes intactos al final
hermes config get prompt_caching.cache_ttl         # 5m por defecto; "1h" en sesiones con pausas
```

Ojo con bajar `compression.threshold` «para ahorrar»: compactar antes significa compactar más veces
y perder detalle. En un contexto de 1M, el 0,50 ya son 500k tokens; el ahorro real viene de hacer
menos llamadas y de leer menos por llamada, no de comprimir antes.

## 5. Coste fijo que se paga en cada llamada

```python
import pathlib, re
skills = sum(len(re.search(r"^description:\s*(.+)$", p.read_text(errors="ignore"), re.M).group(1))
             if re.search(r"^description:\s*(.+)$", p.read_text(errors="ignore"), re.M) else 0
             for p in pathlib.Path("~/.hermes/skills").expanduser().rglob("SKILL.md"))
print("descripciones de skills:", skills, "chars ≈", skills // 4, "tokens por llamada")
```

Cada skill instalada se paga en todas las sesiones, incluso en las que no se usa. Lo que es
conocimiento de un proyecto (cómo se opera X, el baseline de Y) va en la skill de ese proyecto; la
memoria se reserva para lo que aplica a cualquier sesión.

## 6. El otro eje: el modelo

Antes de tocar la configuración, mide el modelo con una tarea real y esfuerzo distinto. Con
`deepseek-flash` en una tarea de código con tests ocultos, esfuerzo por defecto 38 s / 7.377 tokens,
`reasoning_effort: low` 5 s / 1.344 tokens, **mismo resultado correcto**. El esfuerzo alto se reserva
para análisis y decisiones; no para leer, editar o listar.
