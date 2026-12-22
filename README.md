# AI Factory

[![tests](https://github.com/saicojavc/ai-factory/actions/workflows/tests.yml/badge.svg)](https://github.com/saicojavc/ai-factory/actions/workflows/tests.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)

**In English:** a software factory run by agents. Departments produce a binding design briefing, the
spec fixes which files each stage may touch, work happens in an isolated git worktree, review runs in
a clean context, and a set of deterministic gates — not the model — decides whether the change can be
merged. One writer at a time by design. Pure Python standard library, no third-party dependencies;
works with CLIs (Hermes, Claude Code) and with IDE agents through a file-marker adapter.
`bash tests/smoke.sh` runs the suite. History in [CHANGELOG.md](CHANGELOG.md); how to contribute in [CONTRIBUTING.md](CONTRIBUTING.md).

---

Una fábrica de software con agentes: departamentos especializados, specs con propiedad de
ficheros, worktrees aislados, revisión en contexto limpio, gates deterministas y un libro
de cuentas de todo lo que pasó.

La regla que ordena el diseño: **las escrituras van en un solo hilo; los demás
departamentos aportan criterio, no acciones.** Es lo que la evidencia de producción
sostiene (Cognition, DORA 2025, Faros 2026): varios agentes escribiendo a la vez fragmentan
las decisiones y la revisión se convierte en el cuello de botella real.

## Requisitos

- Python 3.11 o superior, **sin dependencias de terceros**: todo el `lib/` es biblioteca estándar.
- Un CLI de agente en el `PATH` que acepte un prompt y trabaje sobre un directorio: `hermes`,
  `claude` o el `stub` que trae el propio repo para probar el flujo sin gastar tokens.
- `git` con soporte de worktrees (cualquier versión de los últimos años).

El adaptador se elige en `factory.toml` con `adapter = "hermes" | "claude" | "stub"`; no hay nada
que instalar por `pip`.

## Usarlo desde un IDE (Antigravity, Android Studio, Cursor)

Esos agentes no tienen un CLI headless al que el pipeline pueda llamar, así que hay un
adaptador **`manual`**:

1. Pon `adapter = "manual"` en `[agents.<rol>]` de `factory.toml`.
2. Lanza `python3 bin/factory run <spec>`. El factory crea el worktree y deja el encargo en
   `runs/<spec>/manual/<rol>-prompt.md` (fuera del worktree, para no ensuciar el gate de propiedad).
3. Abre ese worktree en el IDE y deja que su agente lo resuelva, respetando `AGENTS.md`.
4. Cuando termine, el agente (o tú) escribe `runs/<spec>/manual/<rol>-done.json` con
   `{"ok": true}`. El pipeline sigue y aplica los gates.

Mientras ese fichero no exista, el run espera y termina en timeout (exit 124). El marcador es
la única prueba de que el trabajo está hecho.

**Las reglas para el agente viven en `AGENTS.md`** (raíz del repo): un solo escritor, solo los
ficheros de `files_owned`, gates que deciden y merge humano. Antigravity las lee como reglas de
workspace y el agente de Android Studio como instrucciones de proyecto.

## Diseño

El repo trae las skills de diseño en `skills/` (formato Agent Skill): `compose-design`,
`color-palettes`, `design-md`, `impeccable` y `animate`. Un spec con `design = true` ejecuta
antes el departamento `design`, que devuelve `runs/<spec>/design.md` — un briefing vinculante
que el implementador recibe dentro de su prompt. Ver `skills/README.md`.

## Windows

Lo que hay que tener instalado: **Python 3.11+** (desde python.org, marcando *Add python.exe to
PATH*) y **Git for Windows**. Nada más para el núcleo. `bash` solo si vas a correr el smoke.

```powershell
python bin\factory doctor          # dice exactamente qué falta en tu máquina
python bin\factory validate --plan
$env:FACTORY_STUB="1"; python bin\factory run demo-mathx   # prueba sin tokens
```

- La CLI se invoca como `python bin\factory` (en Windows no hay shebang ni bit de ejecución).
- Los checks se traducen solos: `./gradlew` → `gradlew.bat`, `python3` → `python`,
  `./algo.py` → `python algo.py` (`lib/platform_compat.py`).
- **Usa comillas dobles** dentro de los comandos de `[checks]`: cmd.exe no entiende las simples.
- El SDK de Android se detecta por `ANDROID_HOME` / `ANDROID_SDK_ROOT`; para compilar hace falta
  JDK 17. `factory scaffold` escribe `local.properties` con la ruta que encuentre.
- Clona en una ruta corta (`C:\dev\ai-factory`) y activa las rutas largas de Windows si vas a
  acumular worktrees: `git config --system core.longpaths true` (requiere administrador).
- `tests/smoke.sh` es bash: Git Bash o WSL. Para una verificación sin bash:
  `python tests\test_portabilidad.py`.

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

1. **Guard + Ownership** — mientras el implementador trabaja, `lib/guard.py` vigila el
   worktree cada segundo: lo que toque fuera de `files_owned` se restaura desde git (o se
   borra, si es nuevo) **en el acto**, y el incidente bloquea el run. El gate posterior se
   queda como segunda red: con `FACTORY_NO_GUARD=1` se comprueba que sigue cazando lo mismo.
   Sin esto, cada agente "arregla" algo fuera de su alcance y las specs paralelas se pisan.
2. **Checks** — comandos que corren en el worktree y salen con código distinto de 0 si
   algo se rompe. No los decide el modelo; los decide el shell. Un "NO TESTS RAN" (exit 5
   de unittest) cuenta como fallo, que es justo lo que quieres.
3. **Blockers de revisión** — el revisor solo puede bloquear por requisito incumplido, bug,
   seguridad o fichero ajeno. El estilo va en `notes`.
4. **Merge** — `auto_merge = false` por defecto: la rama queda lista y decides tú. Esta es
   la parte que la industria sigue sin automatizar con garantías, y prefiero que se vea.

## Permisos y modelos por rol

Cada departamento declara con qué modelo corre y a qué herramientas llega. Sin `yolo` el CLI
pide aprobación y un run desatendido se cuelga, así que el permiso se concede **explícitamente**
y solo donde hace falta:

```toml
[agents.review]
adapter = "hermes"
model = "deepseek-v4-pro"   # caro: piensa
toolsets = "file"            # sin terminal: no puede ejecutar nada
yolo = true                  # solo escritura de review.json
```

- `models`: el caro para implementar y revisar; el barato para spec, diseño y assess.
- `toolsets`: `file`, `terminal`, `web`… lo que no declares, no existe para ese agente.
- `yolo` / `permission_mode`: en Claude se traduce a `--dangerously-skip-permissions` y
  `--allowedTools` / `--disallowedTools`.
- El revisor corre en el directorio del run, no en el worktree: recibe el diff como texto y
  solo puede escribir `review.json`. No hay forma de que toque el repo.

La revisión se puede apagar por spec con `review = false`, para cambios triviales donde
pagar dos modelos no tiene sentido. Los checks y el gate de ownership siguen igual.

Las lanes de un mismo nivel se ejecutan **en paralelo** cuando sus `files_owned` no se cruzan
(lo garantiza `spec.plan`); las de un mismo lane, en orden.


## Coste por run

Cada stage anota `tokens_est` (~4 caracteres por token: sirve para saber qué rol se come el
presupuesto, no para facturar) y el ledger del run suma el total, junto con
`guard_incidents`. Con `models` por rol se ve de un vistazo si el caro está haciendo trabajo
de barato.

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
