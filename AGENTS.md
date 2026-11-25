# AGENTS.md — reglas para agentes que trabajan en este repo

Este repositorio es una **fábrica de software con agentes**: departamentos especializados,
specs con propiedad de ficheros, worktrees aislados y **gates deterministas** que deciden si
un cambio pasa. Lo leen Antigravity, el agente de Android Studio, Cursor y cualquier agente
que respete `AGENTS.md`.

Si eres un agente trabajando aquí, estas reglas no son sugerencias: el pipeline rechaza el
trabajo que las incumple.

## Las cuatro invariantes

1. **Un solo escritor.** Solo el departamento `implement` escribe código. Review y design
   producen artefactos en `runs/<spec>/`, nunca tocan el repositorio.
2. **Propiedad de ficheros.** Cada spec declara `files_owned`. Modificar un fichero fuera de
   esa lista **hace fallar el run** (`stages.ownership.stray`). Si crees que necesitas tocar
   otro fichero, para y dilo; no lo toques por tu cuenta.
3. **Los gates deciden, no el modelo.** `[checks]` del spec son comandos de shell; su código de
   salida es el veredicto. No edites el spec ni los tests para que pasen.
4. **El merge es humano.** `auto_merge = false`. Un run verde deja `factory/<id>` listo, no
   integrado.

## Dónde está cada cosa

```
specs/       un .toml por encargo: requirements, files_owned, checks, stack, design
depts/       el prompt de cada departamento (implementer, reviewer, design, spec, product-review)
lib/         el motor: pipeline, gates deterministas (stack_android, stack_web), adaptadores
skills/      Agent Skills de diseño (compose-design, color-palettes, impeccable, design-md, animate)
templates/   spec de ejemplo y scaffold Android de 10 módulos
tests/       smoke suite offline (37 aserciones) y repos de fixture
runs/        artefactos de cada ejecución (no se editan a mano)
```

## Cómo se ejecuta

```bash
python3 bin/factory status          # en Windows: python bin\factory status
python3 bin/factory validate --plan # valida specs y calcula orden/dependencias
python3 bin/factory run <spec>      # pipeline completo, sin merge
bash tests/smoke.sh                 # 37 aserciones, sin red y sin tokens
```

El adaptador se elige en `factory.toml`: `hermes`, `claude`, `stub` o `manual`.

## Dentro de un IDE: modo `manual`

Antigravity y el agente de Android Studio **no exponen un CLI** que el pipeline pueda llamar.
Con `adapter = "manual"` el factory hace esto:

1. Escribe el encargo en `runs/<spec>/manual/<role>-prompt.md` (fuera del worktree: dentro
   contaría como fichero no declarado y el gate de propiedad tumbaría el run).
2. Espera (hasta `timeout_s`) a que el agente escriba `runs/<spec>/manual/<role>-done.json` con
   `{"ok": true, "notes": "..."}`.
3. Sigue con los gates: ownership, checks, review.

El agente del IDE debe: abrir el worktree, leer ese prompt, hacer el trabajo **solo en los
ficheros de `files_owned`**, y escribir el marcador al terminar. Si no lo escribe, el run se
queda esperando y muere por timeout (exit 124).

## Diseño: carga las skills antes de tocar UI

Si el encargo incluye interfaz, lee la skill correspondiente de `skills/` — están en el
formato abierto `SKILL.md`:

- **Android/Compose**: `skills/compose-design/SKILL.md` y `skills/color-palettes/SKILL.md`
  (obligatorias). Tokens en `skills/design-md/`.
- **Web**: `skills/impeccable/SKILL.md` y `skills/animate/SKILL.md`.
- Criterio de Jorge: **nada decorativo**; el movimiento tiene que comunicar algo. Contraste
  medido, no estimado (mínimo 4.5:1 en texto normal).

Un spec activa el departamento de diseño con `design = true`; el briefing resultante
(`runs/<spec>/design.md`) es vinculante para el implementador.

## Plataforma

- Linux/macOS: `./bin/factory ...`, checks con `./gradlew`.
- Windows: `python bin\factory ...`, y el pipeline traduce `./gradlew` a `gradlew.bat`
  automáticamente (`lib/platform_compat.py`). `tests/smoke.sh` necesita Git Bash o WSL.
- El SDK de Android se detecta por `ANDROID_HOME`, `ANDROID_SDK_ROOT` o la ruta por defecto
  de cada sistema.

## Lo que no se hace nunca

- Escribir fuera de `files_owned`, aunque el arreglo parezca obvio.
- Editar `checks`, `tests/` o los fixtures para que un gate pase.
- Tocar `runs/<spec>/result.json` o `state/ledger.jsonl`: son el registro de auditoría.
- Hacer merge a la rama principal por iniciativa propia.
- Añadir dependencias al `lib/` (es biblioteca estándar a propósito).
