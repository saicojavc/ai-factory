---
name: ai-factory
description: Run, extend or debug the ~/ai-factory agent factory.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [multi-agent, software-factory, git-worktrees, gates]
    category: autonomous-ai-agents
    requires_toolsets: [terminal, file]
---

# AI Factory (~/ai-factory)

## When to Use

- Jorge asks to run, extend, inspect or debug the agent factory in `~/ai-factory`.
- A task needs a spec-driven multi-department run (implement → review → checks → merge).
- He wants to know what the factory has done: start with `./bin/factory status`.

Use this when Jorge asks about the agentic software factory: departments, specs, gates,
worktrees, or the `factory` CLI. The project lives at `~/ai-factory` and is its own git repo.

It is a working base, smoke-tested on this machine: the demo spec `demo-mathx` completed a
real end-to-end run (implement → review → checks → merge) with the `hermes` adapter.

## Repositorio publicado

Vive en **https://github.com/saicojavc/ai-factory**, marcado como *template*: «Use this template»
crea una copia limpia sin el historial de Jorge, que es lo que deben usar otros agentes.

**Público desde 2026-12-10** (verificado por API: `private: false`). El botón de template solo
sirve para terceros mientras siga público; si se vuelve a cerrar, deja de funcionar.

Para publicarlo hubo que sacar del árbol **y del historial** los documentos personales
(`docs/opiniones/`, hoy en `~/.hermes/opiniones/`) y `specs/crm-architecture-baseline.toml` (hoy en
`~/.hermes/specs-privadas/`). Quitarlos del árbol no basta: siguen siendo alcanzables por SHA.

```bash
cp -a .git /tmp/ai-factory-git-backup          # siempre, antes de tocar el historial
FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch -f --index-filter \
  'git rm -r --cached --ignore-unmatch docs/opiniones specs/crm-architecture-baseline.toml' \
  --prune-empty HEAD
git for-each-ref --format='%(refname)' refs/original | xargs -r -n1 git update-ref -d
git reflog expire --expire=now --all && git gc --prune=now
```

Verificación, no sensación: `git log --all --oneline -- <ruta>` vacío **y** `git cat-file -t <sha>`
diciendo que el commit ya no existe. Los `refs/original` mantienen vivos los commits viejos aunque el
filtro haya corrido, y `git log --all` los sigue enseñando hasta ese borrado.

Al publicar: `LICENSE` (MIT a nombre de Jorge), sección de requisitos en el README (Python 3.10+,
cero dependencias, un CLI de agente, git con worktrees) y aviso de que los specs corren con `--yolo`.
El push va con `GITHUB_TOKEN` de `~/.hermes/.env` pasado por `credential.helper`, nunca en la URL del
remoto: un token dentro de la URL se queda escrito en `.git/config` y en el historial del shell.
Receta que funciona sin dejar rastro (askpass temporal, borrado al final):

```bash
TOKEN=$(grep -m1 '^GITHUB_TOKEN=' ~/.hermes/.env | cut -d= -f2- | tr -d '"')
ASK=$(mktemp); printf '#!/bin/sh\ncase "$1" in *[Uu]sername*) echo "x-access-token";; *) echo "$GITHUB_TOKEN";; esac\n' > "$ASK"
chmod 700 "$ASK"
GIT_TERMINAL_PROMPT=0 GIT_ASKPASS="$ASK" GITHUB_TOKEN="$TOKEN" git push origin HEAD
rm -f "$ASK"
```

Se usa igual para clonar repos privados (`git clone https://github.com/<owner>/<repo>.git`), que es
el primer paso de cualquier auditoría.

## Commands

```bash
cd ~/ai-factory
./bin/factory status                 # ledger: what ran, passed, merged
./bin/factory doctor                 # ¿puede este entorno ejecutar el factory? (python, git, adapters, sdk)
./bin/factory validate --plan        # spec validation + dependency/collision plan
./bin/factory run <spec> [--merge]   # full pipeline (default: no merge, human gate)
./bin/factory run-all [--merge]      # every spec in dependency order
./bin/factory new "<intent>"         # spec department drafts specs/<slug>.toml
./bin/factory assess <doc.pdf|md>    # opinión de producto sobre una propuesta (no código)
./bin/factory scaffold mi-app --package com.acme.miapp   # app nueva desde el baseline
FACTORY_STUB=1 ./bin/factory run <spec>   # deterministic stub departments, zero tokens
bash tests/smoke.sh                  # 42 assertions (Android + web + manual/design + guardián), offline, must stay green
```

`run` exits 0 on pass, 2 on a blocked gate, 3 on an invalid spec. Read the reason from
`runs/<spec>/result.json` (`stages.ownership.stray`, `stages.checks.results`,
`stages.review.blockers`).

## Architecture (do not break these invariants)

- **Un escritor por worktree.** Cada spec escribe en su propia rama/worktree y el revisor no escribe
  en el repo. `spec.plan()` agrupa specs cuyos `files_owned` son disjuntos en lanes y, desde el
  cambio de paralelismo, **las lanes de un mismo nivel corren a la vez** (hilos); dentro de una lane,
  en serie. Dos specs que comparten ficheros nunca caen en la misma lane, así que la regla no se rompe:
  lo que no se puede es dejar que dos agentes escriban el mismo fichero.
- **Ownership gate.** Any changed file outside `files_owned` fails the run. Computed from
  `git diff --name-only base..HEAD`, so untracked files (`__pycache__`) never trip it.
- **Checks gate.** Shell commands in the spec decide pass/fail, not the model.
- **Reviewer gets clean context**: spec + diff only, never the implementer's log.
- **Merge is off by default** (`auto_merge = false`). A pass leaves `factory/<id>` ready.

## Pitfalls learned the hard way

- **TOML ordering.** `intent` and `requirements` must appear BEFORE any `[checks]` table, or
  they become keys of that table and `validate` reports "missing key: intent".
- **Worktree paths are permanent.** A rerun of the same spec creates `<spec>-2` run dir and
  the `factory/<id>-2` branch. Seeing `-2` is normal, not a bug.
- **Target repo must be clean** before a run: the factory merges into the checked-out branch, and
  `git status --porcelain` counts untracked files too. On a real project the only dirt is usually
  an IDE file (`.idea/AndroidProjectSystem.xml`): move it to `~/.hermes/cache/scratch/<name>/`
  rather than committing junk into the user's repo or stashing (a stash silently changes what the
  next run bases on).
- **No per-spec agent override.** `agents.call()` reads `[agents.<role>]` from `factory.toml` only,
  so a heavy spec (deep analysis, big doc, large refactor) needs `timeout_s` / `max_turns` raised
  there — 40 turns and 600 s is the demo default and times out on real analysis. Bump it, note it
  as a change to the factory, and put it back afterwards if the next spec is small.
- **`yolo` es por rol, no global.** Sin `yolo = true` el CLI pide aprobación y un run desatendido se
  cuelga esperando; con él, ese rol corre lo que quiera. Se concede solo donde hace falta y siempre
  acotado por `toolsets`.
- **`toolsets` es la barrera real.** Un rol con `toolsets = "file"` no tiene terminal: aunque el
  prompt le pida ejecutar tests, no puede. Ese es el mecanismo que mantiene al revisor de solo
  lectura, no la frase «do not modify any file» del prompt.
- **`hermes` adapter** calls `hermes chat [-m <model>] [-t <toolsets>] --query-file <prompt> -Q
  --max-turns N --run-budget T [--yolo]`. Never pass long prompts via `-q`; use the file. En Claude
  los mismos campos se traducen a `--model`, `--allowedTools`, `--disallowedTools`,
  `--permission-mode` y `--dangerously-skip-permissions`.
- **El argv se prueba sin lanzar procesos.** `agents.build_cmd(name, rc, prompt_path, timeout)` está
  separado de `call` justo para eso: `tests/test_permisos_roles.py` comprueba modelo, toolsets y flags
  por rol en milisegundos. Cualquier opción nueva del adaptador se añade ahí, no solo en `call`.
- **`bin/factory` no importa `agents`** de serie: cualquier comando nuevo que llame a
  `agents.call(...)` falla con `NameError` a mitad, después de haber hecho el trabajo caro. Añade
  `import agents  # noqa: E402` junto a los otros imports de `lib/`.
- **`core.ledger()` recibe UN dict**, no `(evento, dict)`: `core.ledger({"event": "assess", ...})`.
  La firma equivocada solo revienta al final del comando, cuando ya está todo hecho.
- **Escapes al parchear Python.** Un `patch`/`write_file` con `\s`, `\n` o `\*` puede dejar dobles
  barras en el fuente; el archivo compila y falla en ejecución con `re.PatternError: multiple
  repeat`. Tras parchear regex, ejecuta el patrón (`python3 -c 'import re; re.compile(...)'`) o el
  comando completo — no lo des por bueno porque `ast.parse` pase.
- **`tests/smoke.sh` no tiene funciones `ok`/`fail`.** Cuenta con `echo "  ok …"; pass=$((pass+1))`
  en línea. Un bloque nuevo que llame a `ok "…"` imprime «command not found», no suma y el total
  apenas se mueve: parece que el test pasa y en realidad no cuenta. Copiar el patrón de al lado y
  comprobar que el número final sube exactamente en las aserciones añadidas.
- **Stub adapter writes `test_extra_files`** when present — that is the hook the stray-file
  fixture uses. Do not remove it or `tests/smoke.sh` loses its negative case.

## Stack profiles

A spec sets `stack = "android"` to inherit `[profiles.android]` from `factory.toml`:
conventions from `depts/android.md` injected into both prompts, default Gradle checks when the
spec declares none, and the module/layer boundary gate from `lib/stack_android.py`. The gate
reads the repo's `settings.gradle.kts`, classifies modules by name (`:core:domain` → domain,
`:feature:x` → feature) and fails on `module_scope`, `feature_isolation` and
`<layer>_imports_<layer>`. Details and the tooling shortlist (Konsist, Roborazzi, Turbine,
Room migration helper): see the `android-kotlin-clean` skill and `docs/android.md`.
Stub fixtures for it live in `tests/fixtures/android-*.toml` against `tests/android-repo`
(8 fake Gradle modules); the smoke suite is 42 assertions (30 Android + 6 web + 1 de manual/design
+ 2 del guardián + 2 de permisos por rol). The profile's conventions now mirror
Jorge's CRM baseline (`docs/android-baseline.md`, copied from `~/StudioProjects/crm/docs/`), and
the gate additionally blocks `feature -> data/network/database` and
domain files importing `retrofit2`/`okhttp3`/`androidx.room`/gson.

### App nueva: `factory scaffold`

`bin/factory scaffold <nombre> --package <pkg>` copia `templates/android-starter` (10 módulos,
~77 ficheros, una Activity, Compose, Hilt, Room, Retrofit, DataStore, `ResultValue` y `Navigator`),
sustituye el paquete, escribe `local.properties` y valida los límites de capa (exit 10 si incumple).
El template se regenera con `scripts/gen_android_starter.py`, que es la fuente de verdad.

**Un scaffold no está terminado hasta que compila.** Tres fallos de esta clase solo aparecen en el
build, no leyendo los ficheros: Hilt exige `ksp(libs.hilt.compiler)` en cada módulo con el plugin;
Dagger rechaza un `@Provides` llamado `default` y el error de KSP no lo menciona; y `:core:domain`
necesita `javax.inject` explícito porque no depende de Hilt a propósito. Detalle, árbol de módulos
y la instalación de JDK: `references/android-starter.md`.

## Propuestas: `factory assess`

Cuando Jorge manda una propuesta (PDF de MVP, plan de negocio) y pide "que el factory la analice",
no es un spec: es el departamento de producto.

```bash
./bin/factory assess "<ruta>.pdf"
# -> runs/assess-<slug>/{prompt.md,output.log,verdict.json} + evento "assess" en el ledger
```

- La rúbrica vive en `depts/product-review.md`: verificar las afirmaciones que sostienen el
  argumento (ley, precios, competidores) con búsqueda web, atacar el eslabón débil, costear lo que
  el documento omite, y cerrar con `VEREDICTO: GO | VALIDATE FIRST | STOP`.
- Extrae el texto con `pdftotext -layout` y trunca a 60 000 caracteres; el prompt se guarda para
  poder repetir el análisis sin volver a montarlo.
- El agente corre con `--yolo` y herramientas: puede buscar en web y citar fuentes. Tarda 4-6 min;
  lánzalo en background con notify, no bloqueando el turno.
- **Su veredicto no es la verdad.** Es una segunda lectura; contrasta tú los datos que deciden
  (precios del competidor, el artículo del estatuto) antes de repetirlos al usuario. En la primera
  pasada acertó el 90 % y falló una cifra de mercado que sí estaba publicada.

## Usarlo desde un IDE: adaptador `manual`

Antigravity y el agente de Android Studio no exponen CLI headless, así que el pipeline no
puede llamarlos como a `hermes` o `claude`. Para eso está `adapter = "manual"`:

- Escribe el encargo en `<run>/manual/<role>-prompt.md` y espera (hasta `timeout_s`) a que
  exista `<role>-done.json` con `{"ok": true}`. Sin marcador: exit 124.
- **La bandeja va fuera del worktree** (`runs/<spec>/manual/`). Escribirla dentro crea ficheros
  no declarados, `gitx.commit_all` los commitea y el gate de propiedad tumba el run con
  `stray: ['.factory/manual/...']`. El pipeline pasa `manual_dir` en el `ctx` de cada llamada.
- Borra marcadores viejos al empezar, así que un `done.json` de la corrida anterior no da un
  falso pase.
- El worktree se abre en el IDE y el agente trabaja ahí siguiendo `AGENTS.md`.

`AGENTS.md` es la pieza que hace usable el factory en cualquier IDE: los dos (Antigravity como
reglas de workspace, Android Studio como instrucciones de proyecto) lo leen. Contiene las cuatro
invariantes, el contrato del adaptador manual, dónde vive cada cosa y las reglas de diseño.

## Departamento de diseño y skills

- `skills/` trae copias en formato Agent Skill de `compose-design`, `color-palettes`,
  `design-md`, `impeccable` y `animate`. Antigravity soporta el estándar, así que el agente las
  carga por nombre.
- Un spec con `design = true` ejecuta `depts/design.md` antes de implementar; el briefing queda en
  `runs/<spec>/design.md` y se inyecta tal cual en el prompt del implementador (vinculante).
- Las copias vienen de `~/.hermes/skills/creative/`: si cambia la original, se recopia; no se
  editan a mano en el repo.

## Windows

- `bin/factory` es Python: en Windows se invoca `python bin\factory` (no hay shebang en cmd).
- **Lo primero en una máquina nueva es `python bin\factory doctor`**: comprueba versión de Python,
  git con worktrees, que el binario de cada adaptador esté en el PATH, bash, SDK y JDK, y sale
  con código 1 si hay algo bloqueante. Evita depurar a ciegas un `run` que falla por entorno.
- `lib/platform_compat.py` traduce los checks (`./gradlew` → `gradlew.bat`, `python3` → `python`,
  `./algo.py` → `python algo.py`) y detecta el SDK por `ANDROID_HOME`, `ANDROID_SDK_ROOT` o la
  ruta por defecto de cada SO. Sin él, cualquier spec `stack = "android"` falla en Windows.
- **Los `[checks]` van con comillas dobles**: cmd.exe no entiende `python -c 'print(1)'`, así que un
  spec portable escribe `python -c "print(1)"`. La traducción de rutas no arregla las comillas.
- Rutas largas: cada worktree suma profundidad; con muchos runs hace falta
  `git config --system core.longpaths true` (administrador) o clonar en `C:\dev\<repo>`.
- `tests/smoke.sh` es bash: necesita Git Bash o WSL. Verificación sin bash:
  `python tests\test_portabilidad.py`.

## Auditar un repo existente (sin ejecutar implement)

Cuando Jorge dice "que la AI Factory revise este repo", no es un `run`: el pipeline siempre
implementa primero y modificaría el código a auditar. Se reutiliza el **departamento de review**
invocado a mano, con la misma rúbrica de `depts/reviewer.md`:

```bash
cat depts/reviewer.md > prompt.md   # + spec/promesa + evidencia (grep, tests, respuestas HTTP)
hermes chat --query-file prompt.md -Q --max-turns 8 --run-budget 620
```

Receta completa, con la evidencia mínima que hay que reunir y los pitfalls: `references/review-external-repo.md`.
Dos reglas que deciden la calidad: **la evidencia se recoge ejecutando** (un `grep` vacío de
"http|urllib|dio" demuestra que la ingesta no existe, y eso es un blocker de primer nivel) y **el
veredicto se contrasta** — el reviewer solo ve lo que le pegaste.

## Specs whose deliverable is a document

A doc-only spec (analysis, ADR, baseline) declares `[checks]` with the reusable contract gate
`scripts/verify_arch_doc.py <repo> <contract.json>`: it asserts required headings, required
literal tokens, that every module in `settings.gradle.kts` is mentioned, and that every `.kt`
path cited in backticks exists in the worktree (catches a doc that invents files). Keep the
contract OUTSIDE the target repo and pin the script's sha256 in the first check command, or the
agent can edit the checker. `specs/crm-architecture-baseline.toml` is the worked example.

## After a run

A green run means the gates agree with the spec, **not** that the artifact is correct. Before
reporting success:

- Re-derive the document's headline numbers yourself with greps against the repo
  (`grep -rl '@HiltViewModel' --include='*.kt' . | wc -l`, module counts from
  `settings.gradle.kts`). The reviewer only sees spec + diff, so it can confirm a count is
  self-consistent and still be off by one against reality — rechecking found exactly that.
- Fix small factual errors directly in the document and commit them separately, instead of a
  second full factory run for an errata.
- Additive deliverables (docs, new modules) can be merged into the working branch once audited;
  the run itself always stops at the human gate and leaves `factory/<id>` ready.
- When Jorge asks for the report on a messaging platform, deliver it with
  `hermes send -t telegram --file report.md --json` and read `success`/`message_id` back
  (`hermes send --list` shows targets) — the factory run's own output goes nowhere.

## Extending

A new department = one `.md` in `depts/` + `[agents.<role>]` in `factory.toml` + one call
`agents.call("<role>", prompt_path, wt, {...})` in `lib/pipeline.py`. Sensible next roles:
`security` (SAST/deps), `docs`, `ops` (deploy + incidents), `triage` (signals → specs).

Known gaps (be honest about them): el presupuesto en tokens es una **estimación** por caracteres, no
la factura del proveedor; y un reviewer puede aprobar sin mirar, porque los checks son la única red
que no se puede negociar.

## Guardián de escritura (el hook que corta antes)

El gate de ownership es post-hoc: cuando bloquea, el agente ya escribió. `lib/guard.py` lo adelanta.
Mientras corre el implementador, un hilo compara el árbol cada segundo y **revierte en el acto** lo que
caiga fuera de `files_owned`: los ficheros versionados se restauran con `git checkout --` y los nuevos
se borran. El incidente queda en `stages.guard.incidents` y tumba el run.

- No intercepta llamadas a herramientas: compara el árbol, así que vale igual para `hermes`, `claude`
  y el adaptador `manual` de IDE.
- Se apaga con `FACTORY_NO_GUARD=1` (o `gates.enforce_guard = false`) para comprobar que el gate
  post-hoc sigue cazando lo mismo. **Las dos redes se prueban**: un fixture que espera
  `stages.ownership.stray` deja de fallar cuando el guardián borra el fichero antes, así que hay que
  separar la aserción en dos corridas, con y sin guardián, en vez de dar el test por roto.
- Ignora `.git/`, `runs/`, `.factory/`, `node_modules/`, `build/`, `.gradle/` y `__pycache__/`; si se
añade otro directorio de trabajo, va a `IGNORAR` o el guardián lo borrará en mitad de un run.

Coste: cada stage anota `tokens_est` (~4 caracteres/token) y el ledger del run suma el total con
`guard_incidents`. Sirve para ver qué rol se come el presupuesto, no para facturar.

## Permisos, modelos y coste por rol

Cada departamento declara con qué modelo corre y a qué llega:

```toml
[agents.review]
adapter = "hermes"
model = "deepseek-v4-pro"   # caro: piensa
toolsets = "file"           # sin terminal
```

- Reparto que funciona: caro (`deepseek-v4-pro`) para implement y review; barato (`deepseek-flash`)
  para spec, design y assess. Un cambio de tres líneas no puede costar lo mismo que uno de arquitectura.
- `spec.plan()` paraleliza lanes disjuntas, así que el coste por nivel baja sin tocar la seguridad.
- **El revisor corre en `run_dir`, no en el worktree**: recibe el diff como texto y solo puede escribir
  `review.json`. Antes corría dentro del worktree y el aislamiento dependía del prompt.
- `review = false` en el spec se salta la revisión (para cambios triviales); los checks y el gate de
  ownership siguen corriendo. El stage queda como `adapter: skipped` en `result.json`.

Del vídeo de MoureDev sobre equipos de agentes (transcripción, no vista) salen seis reglas que
coinciden con este diseño: empezar con un agente, dividir por zona y no por tarea, subagente con
contexto limpio y encargo acotado, permisos mínimos, modelo caro para pensar y barato para ejecutar, y
revisor independiente. Las cuatro primeras y la última ya están implementadas; la de modelos, también.
Lo que el vídeo no resuelve y aquí tampoco del todo: el presupuesto exacto en tokens por rol
(hay estimación por caracteres, no factura del proveedor).

## Baseline Android de Jorge (contrato normativo)

- Fuente del análisis: `~/StudioProjects/crm` (rama `dev`), `docs/ARCHITECTURE.md`.
- Contrato que se inyecta en cada spec: `~/ai-factory/docs/android-baseline.md`, redactado desde
  `~/ai-factory/depts/android.md`.
- El gate que lo comprueba es `lib/stack_android.py`; el scaffold que lo cumple, `bin/factory scaffold`
  sobre `templates/android-starter` (10 módulos, una Activity, Compose, Hilt, Room, Retrofit).
- Para compilar hace falta `JAVA_HOME=~/.jdks/jdk-17.0.21+9`; sin él Gradle falla con
  «JAVA_HOME is not set and no 'java' command could be found».
