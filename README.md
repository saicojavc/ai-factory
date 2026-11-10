# AI Factory (base)

Una fábrica de software con agentes: departamentos especializados, specs con propiedad de
ficheros, worktrees aislados, revisión en contexto limpio, gates deterministas y un libro
de cuentas de todo lo que pasó.

La regla que ordena el diseño: **las escrituras van en un solo hilo; los demás
departamentos aportan criterio, no acciones.** Es lo que la evidencia de producción
sostiene (Cognition, DORA 2025, Faros 2026): varios agentes escribiendo a la vez fragmentan
las decisiones y la revisión se convierte en el cuello de botella real.

## Requisitos

- Python 3.10 o superior, **sin dependencias de terceros**: todo el `lib/` es biblioteca estándar.
- Un CLI de agente en el `PATH` que acepte un prompt y trabaje sobre un directorio: `hermes`,
  `claude` o el `stub` que trae el propio repo para probar el flujo sin gastar tokens.
- `git` con soporte de worktrees (cualquier versión de los últimos años).

El adaptador se elige en `factory.toml` con `adapter = "hermes" | "claude" | "stub"`; no hay nada
que instalar por `pip`.

## Flujo

```
intención  ──►  [spec]  ──►  spec.toml (requirements + files_owned + checks)
                                  │
                             [implement]  worktree aislado, rama propia
                                  │
                             [review]     contexto limpio: solo spec + diff
                                  │
                             [gates]      ownership + checks deterministas + blockers
                                  │
                             [integrate]  merge solo si el gate pasa (o lo apruebas tú)
```

Cada etapa escribe su artefacto en `runs/<spec>/` y una línea en `state/ledger.jsonl`.
Nada se sobrescribe. `runs/<spec>/result.json` es el parte de la operación.

## Uso

```bash
./bin/factory init ~/repos/mi-proyecto      # deja un repo listo (si no lo es)
./bin/factory new "añadir rate limiting al endpoint /login"   # el depto spec redacta la spec
./bin/factory validate --plan               # valida specs y calcula el orden de ejecución
./bin/factory run demo-mathx                # pipeline completo, sin merge (gate humano)
./bin/factory run demo-mathx --merge        # integra si pasa
./bin/factory run-all                       # todas las specs en orden de dependencias
./bin/factory status                        # qué se ha ejecutado y qué pasó
```

`FACTORY_STUB=1 ./bin/factory run <spec>` ejecuta los departamentos con el adaptador
determinista: cero tokens, cero modelos. Sirve para probar la fontanería y para que el
pipeline sea reproducible en un test.

`bash tests/smoke.sh` comprueba los gates de punta a punta sin gastar un token: ownership,
checks que fallan, y que un run limpio pasa sin mergearse solo. Si un gate deja de morder,
este script lo dice.

## Los gates (lo que de verdad decide)

1. **Ownership** — si el implementador toca un fichero fuera de `files_owned`, falla. Sin
   esto, cada agente "arregla" algo fuera de su alcance y las specs paralelas se pisan.
2. **Checks** — comandos que corren en el worktree y salen con código distinto de 0 si
   algo se rompe. No los decide el modelo; los decide el shell. Un "NO TESTS RAN" (exit 5
   de unittest) cuenta como fallo, que es justo lo que quieres.
3. **Blockers de revisión** — el revisor solo puede bloquear por requisito incumplido, bug,
   seguridad o fichero ajeno. El estilo va en `notes`.
4. **Merge** — `auto_merge = false` por defecto: la rama queda lista y decides tú. Esta es
   la parte que la industria sigue sin automatizar con garantías, y prefiero que se vea.

## Estructura

```
factory.toml        departamentos, adaptadores, gates
bin/factory         CLI
lib/core.py         config, rutas, ledger
lib/spec.py         validación de specs y plan de dependencias
lib/agents.py       adaptadores (hermes | claude | stub)
lib/gitx.py         worktrees, commits, diffs, merge
lib/pipeline.py     las etapas y el gate
depts/*.md          el prompt de cada departamento (aquí se cambia el comportamiento)
specs/*.toml        el trabajo, en un formato que una máquina puede verificar
runs/<spec>/        artefactos de cada ejecución
state/ledger.jsonl  auditoría append-only
```

## Añadir un departamento

Un departamento son dos cosas: un `.md` en `depts/` y una entrada `[agents.<rol>]` en
`factory.toml`. Llamarlo desde `pipeline.py` es una línea:

```python
res = agents.call("seguridad", prompt_path, wt, {"spec": spec})
```

Roles que tiene sentido añadir después: `seguridad` (SAST/dependencias), `docs`,
`ops` (despliegue y respuesta a incidentes), `triage` (convierte señales en specs).

## Límites conocidos (leer antes de confiar)

- **Sin paralelismo real todavía.** `plan()` ya calcula carriles paralelos por propiedad de
  ficheros, pero `run-all` los ejecuta en secuencia. Es deliberado: paralelizar escrituras
  introduce colisiones de fichero, explosión de contexto y fallos invisibles, y prefiero
  que la base sea aburrida y correcta antes que rápida y frágil.
- **Sin control de coste por tokens.** Se acota por tiempo (`timeout_s`, `--run-budget`) y
  por `max_turns`. Añadir presupuesto en dólares requiere que el adaptador devuelva uso;
  hoy no lo hace.
- **El revisor puede equivocarse igual que el implementador.** Los checks son la red: un
  cambio que pasa los tests y el revisor todavía puede ser malo. Por eso el merge no es
  automático por defecto.
- **`--yolo` en `factory.toml`.** Los agentes sin supervisión no pueden responder prompts de
  aprobación. Úsalo en un repo desechable o en un contenedor sin privilegios, no en tu
  máquina de trabajo con acceso a todo.
- **No sustituye al humano en la intención.** El departamento de specs redacta, pero si la
  intención es vaga, la fábrica produce basura verificable.

## Arrancar una app Android nueva

```bash
bin/factory scaffold mi-app --package com.acme.miapp [--dir /ruta]
```

Copia `templates/android-starter`, sustituye paquete y nombre, escribe `local.properties` con el
SDK y valida los límites de capa antes de terminar. Sale con código 10 si el árbol generado
incumple el baseline.

El template (77 ficheros, 10 módulos) cumple `docs/android-baseline.md` desde el primer commit:
una Activity, solo Compose, ocho core, `ResultValue` como único retorno del dominio y navegación
por `Navigator`. Se regenera con `python3 scripts/gen_android_starter.py` — editable a mano, pero
el generador es la fuente de verdad para que un cambio de convención llegue a todas las apps.

**Compilar requiere JDK 17.** La máquina no traía ninguno: está en `~/.jdks/jdk-17.0.21+9`.
Antes de `./gradlew` hay que exportar `JAVA_HOME=~/.jdks/jdk-17.0.21+9`.

## Perfil web (MVC)

```bash
bin/factory run specs/mi-spec-web.toml --no-merge
```

Un spec declara `stack = "web"`. La factoría inyecta `depts/web.md` en los prompts y aplica dos
puertas deterministas antes de la revisión:

1. **`lib/stack_web.py`** — capas MVC (routes, middleware, controllers, services, repositories,
   models, schemas, views, config) y reglas de contenido: sin SQL en controladores ni vistas, sin
   Express en servicios, `process.env` solo en `src/config`, sin `console.log`.
2. **Checks del perfil** — `npm run typecheck`, `npm run lint`, `npm test -- --run --coverage`.

Stack normativo: Node 22 + TypeScript estricto, Express 5, EJS, Zod, PostgreSQL con Kysely,
Vitest/Supertest y Playwright para el flujo crítico. El contrato completo —ASVS 5.0 nivel 2,
Core Web Vitals, WCAG 2.2 AA— está en `docs/web-baseline.md`.

Fixture de referencia: `tests/web-repo` (MVC limpio, 8 capas) y los negativos
`tests/fixtures/web-layer.toml` y `web-view.toml`.
