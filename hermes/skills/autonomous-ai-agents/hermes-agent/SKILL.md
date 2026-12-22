---
name: hermes-agent
description: "Use, configure, theme, extend, and orchestrate Hermes Agent."
version: 3.2.0
author: Hermes Agent + Teknium
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [hermes, setup, configuration, multi-agent, spawning, cli, gateway, bots, bot-mode, features, themes, skins, desktop-plugins, tui-widgets, petdex, development]
    homepage: https://github.com/NousResearch/hermes-agent
    related_skills: [claude-code, codex, opencode]
---

# Hermes Agent

Hermes Agent is an open-source AI agent framework by Nous Research that runs in your terminal, a native desktop app, messaging platforms, and IDEs. It's in the same category as Claude Code (Anthropic), Codex (OpenAI), and OpenClaw — autonomous coding and task-execution agents that use tool calling to interact with your system. Hermes works with any LLM provider (OpenRouter, Anthropic, OpenAI, Google, DeepSeek, xAI, local models, and 20+ others) and runs on Linux, macOS, Windows, and WSL.

What makes Hermes different:

- **Self-improving through skills** — Hermes learns from experience by saving reusable procedures as skills that load into future sessions.
- **Persistent memory across sessions** — remembers who you are, your preferences, environment details, and lessons learned. Pluggable memory backends.
- **Multi-platform gateway** — the same agent runs on Telegram, Discord, Slack, WhatsApp, iMessage, Signal, Matrix, Teams, Email, and a dozen more platforms with full tool access, not just chat.
- **Many surfaces** — the same agent core drives the CLI, the Ink TUI, a native Electron desktop app, a web dashboard, and an ACP server for IDEs (VS Code / Zed / JetBrains).
- **Provider-agnostic** — swap models and providers mid-workflow; credential pools rotate across multiple API keys automatically.
- **Profiles** — run multiple independent Hermes instances with isolated configs, sessions, skills, and memory.
- **Extensible & themeable** — plugins, MCP servers, custom tools, webhook triggers, cron scheduling, skins that theme every surface, desktop UI plugins, TUI widgets, and pet mascots.

**This skill is a hub.** The body covers identity, quick start, spawning/orchestration, and hard invariants. Everything else lives in reference files — **load the matching reference (below) before answering**; do not answer detail questions from the body alone.

**Docs:** https://hermes-agent.nousresearch.com/docs/

## Scope & Verification

This skill is a concise operating guide, not the complete source of truth for every Hermes feature. If a Hermes feature, command, or setting is not mentioned here or in a reference, do not treat that absence as evidence that it does not exist. Check the live repository and official docs before giving a negative answer.

Good verification targets, cheapest first:

- **Every shipped feature, one line each: https://hermes-agent.nousresearch.com/docs/llms.txt.** Start here for any "can Hermes do X?" or "how do I do X?" — it indexes the entire documentation set with a link to the page that answers. It is generated from the docs tree on every build, so it is never behind the product. Fetch it with `web_extract`, or `curl -s https://hermes-agent.nousresearch.com/docs/llms.txt` when web tools are off. The whole documentation set in one file is at `/docs/llms-full.txt`.
- CLI commands: `hermes --help`, `hermes <command> --help`, and `hermes_cli/main.py`
- Source tree: https://github.com/NousResearch/hermes-agent

Never answer "Hermes can't do that" from memory. Hermes ships far more than this skill body describes, and the index exists so a negative answer is always checkable.

## Quick Start

```bash
# Install (shell installer — bootstraps PM, Python, dependencies, and the launcher)
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash

# Interactive chat (default surface; set display.interface: tui to launch the Ink TUI instead)
hermes

# Single query
hermes chat -q "What is the capital of France?"

# Setup wizard  /  pick model+provider  /  health check
hermes setup
hermes model
hermes doctor

# Other surfaces
hermes desktop                 # launch the native desktop app (alias: hermes gui)
hermes dashboard               # web admin panel + embedded chat
hermes proxy                   # OpenAI-compatible local proxy backed by your OAuth provider
```

## Key Paths

```
~/.hermes/config.yaml       Main configuration (settings — never secrets)
~/.hermes/.env              API keys and secrets ONLY (under $HERMES_HOME if set)
$HERMES_HOME/skills/        Installed skills
~/.hermes/skins/            Custom themes (see references/themes.md)
~/.hermes/desktop-plugins/  Desktop app UI plugins (see references/desktop-plugins.md)
~/.hermes/tui-widgets/      TUI widget apps (see references/tui-widgets.md)
~/.hermes/pets/             Installed pet mascots (see references/petdex.md)
~/.hermes/state.db          Canonical session store (SQLite + FTS5)
~/.hermes/sessions/         Gateway routing index, request dumps, *.jsonl transcripts
~/.hermes/logs/             Gateway and error logs
~/.hermes/auth.json         OAuth tokens and credential pools
~/.hermes/hermes-agent/     Source code (if git-installed)
```

Profiles use `~/.hermes/profiles/<name>/` with the same layout. When a profile is active, resolve the real home from `$HERMES_HOME` — never hardcode `~/.hermes`.

## Routing Table — load the reference for the task

| User wants... | Load |
|---|---|
| **Anything not listed below — "can Hermes do X?", "how do I set up X?"** | **https://hermes-agent.nousresearch.com/docs/llms.txt** |
| Bots that chat, run routines, or message each other; the Bots tab | docs: `/user-guide/bot-mode` |
| CLI commands, subcommands, flags, "how do I run X" | `references/cli-reference.md` |
| In-session slash commands | `references/slash-commands.md` |
| Provider setup, API keys, OAuth | `references/providers-and-models.md` |
| config.yaml sections, toolsets, voice/STT/TTS | `references/configuration.md` |
| AGENTS.md / .hermes.md / CLAUDE.md project rules | `references/project-context-files.md` |
| Secret redaction, PII, approval modes, "reset permissions" | `references/security-privacy.md` |
| Delegation, cron, curator, kanban | `references/background-systems.md` |
| MCP servers (add, catalog, `hermes mcp`) | `references/native-mcp.md` |
| Webhook routes and event-driven runs | `references/webhooks.md` |
| A custom theme/skin ("synthwave theme", "change the gold ●") | `references/themes.md` + `templates/skin.yaml` |
| A desktop app UI element (pane, widget, ⌘K command, page) | `references/desktop-plugins.md` + `templates/plugin.js` |
| A live TUI panel or modal widget (ticker, clock, dashboard) | `references/tui-widgets.md` + `templates/clock.mjs` |
| Pet mascots — install, select, scale, diagnose | `references/petdex.md` |
| Windows-specific issues (keybinds, WinError 10106, BOM) | `references/windows-quirks.md` |
| Debugging: voice, tools missing, gateway, aux models | `references/troubleshooting.md` |
| "¿En qué se va el token?", latencia, coste de cron, autoauditoría | `references/token-efficiency-audit.md` |
| Contributing code: adding tools, slash commands, tests | `references/contributor-guide.md` |
| delegate_task "capped at N" reports | `references/delegate-task-concurrency-diagnosis.md` |
| "Can app X use my Nous Portal subscription/OAuth?" | `references/portal-auth-for-third-party-apps.md` |
| Connecting a messaging platform (Telegram, Discord, Slack, WhatsApp, …) | docs: `/user-guide/messaging` |

The reference list above is not the feature list — it is the set of topics that
need more than their docs page. For everything else Hermes ships, fetch
`llms.txt` and it maps the question to the page that answers it.

Two theming rules that hold even without loading the reference: **you apply skins yourself** (`hermes config set display.skin <name>` — every surface repaints live within ~a second; don't tell the user to run `/skin`), and **to tweak one color, edit the ACTIVE skin** (`hermes skin set <key> <hex>`) — never fork `default`, which drops the palette and resets the background.

## Spawning Additional Hermes Instances

Run additional Hermes processes as fully independent subprocesses — separate sessions, tools, and environments.

### When to Use This vs delegate_task

| | `delegate_task` | Spawning `hermes` process |
|-|-----------------|--------------------------|
| Isolation | Separate conversation, shared process | Fully independent process |
| Duration | Minutes (bounded by parent loop) | Hours/days |
| Tool access | Subset of parent's tools | Full tool access |
| Interactive | No | Yes (PTY mode) |
| Use case | Quick parallel subtasks | Long autonomous missions |

### One-Shot Mode

```
terminal(command="hermes chat -q 'Research GRPO papers and write summary to ~/research/grpo.md'", timeout=300)

# Background for long tasks:
terminal(command="hermes chat -q 'Set up CI/CD for ~/myapp'", background=true)
```

### Interactive PTY Mode (via tmux)

Hermes uses prompt_toolkit, which requires a real terminal. Use tmux for interactive spawning:

```
# Start
terminal(command="tmux new-session -d -s agent1 -x 120 -y 40 'hermes'", timeout=10)

# Wait for startup, then send a message
terminal(command="sleep 8 && tmux send-keys -t agent1 'Build a FastAPI auth service' Enter", timeout=15)

# Read output
terminal(command="sleep 20 && tmux capture-pane -t agent1 -p", timeout=5)

# Send follow-up
terminal(command="tmux send-keys -t agent1 'Add rate limiting middleware' Enter", timeout=5)

# Exit
terminal(command="tmux send-keys -t agent1 '/exit' Enter && sleep 2 && tmux kill-session -t agent1", timeout=10)
```

### Multi-Agent Coordination

```
# Agent A: backend
terminal(command="tmux new-session -d -s backend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t backend 'Build REST API for user management' Enter", timeout=15)

# Agent B: frontend
terminal(command="tmux new-session -d -s frontend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t frontend 'Build React dashboard for user management' Enter", timeout=15)

# Check progress, relay context between them
terminal(command="tmux capture-pane -t backend -p | tail -30", timeout=5)
terminal(command="tmux send-keys -t frontend 'Here is the API schema from the backend agent: ...' Enter", timeout=5)
```

### Session Resume

```
# Resume most recent session
terminal(command="tmux new-session -d -s resumed 'hermes --continue'", timeout=10)

# Resume specific session
terminal(command="tmux new-session -d -s resumed 'hermes --resume 20260225_143052_a1b2c3'", timeout=10)
```

### Tips

- **Prefer `delegate_task` for quick subtasks** — less overhead than spawning a full process
- **Use `-w` (worktree mode)** when spawning agents that edit code — prevents git conflicts
- **Set timeouts** for one-shot mode — complex tasks can take 5-10 minutes
- **Use `hermes chat -q` for fire-and-forget** — no PTY needed
- **Use tmux for interactive sessions** — raw PTY mode has `\r` vs `\n` issues with prompt_toolkit
- **For scheduled tasks**, use the `cronjob` tool instead of spawning — handles delivery and retry
- **"delegate_task is capped at N" reports** — see `references/delegate-task-concurrency-diagnosis.md`. Three real cap paths in Hermes; if none fired, the model is self-limiting and rationalising it as "the runtime caps."
- **"Can $external_app use my Nous Portal subscription / OAuth?"** — see `references/portal-auth-for-third-party-apps.md`. Walk the user through three layers (plugin-vs-app, what Portal actually exposes, local-broker-proxy option).

## Surfaces (quick orientation)

- **Desktop app** (`hermes desktop` / `hermes gui`) — native Electron app for macOS/Linux/Windows: streaming chat, session list, Cmd+K palette, drag-and-drop files, native notifications, per-profile remote-gateway login. Extend it with UI plugins — `references/desktop-plugins.md`.
- **Web dashboard** (`hermes dashboard`) — full admin panel: messaging channels, MCP catalog, webhooks, memory, profile builder, plus an embedded `hermes --tui` chat. Secured behind an OAuth/token gate.
- **Ink TUI** (`hermes --tui` or `display.interface: tui`) — terminal UI with docked widget apps — `references/tui-widgets.md`.
- **OpenAI-compatible proxy** (`hermes proxy`) — a local OpenAI API backed by whichever OAuth provider you're signed into. Point Codex CLI, Aider, Cline, or any script at it — no API key.

## Hard Invariants (never violate, regardless of what you loaded)

- **Never break prompt caching** — don't change past context, toolsets, or the system prompt mid-conversation. The only exception is context compression.
- **Message role alternation** — never two assistant or two user messages in a row; only `tool` results can repeat.
- **Secrets in `.env`, settings in `config.yaml`** — never tell a user to put a non-credential setting in `.env`.
- **Profile-safe paths** — `get_hermes_home()` in code, `$HERMES_HOME` when resolving paths in a session.
- **Never hand-edit `config.yaml` for the user** — use `hermes config set KEY VAL`; a stray indent can corrupt the file and break the live gateway.

## Enrutado de modelos en esta máquina

Tres vías, verificadas el 3-nov-2026:

| Trabajo | Modelo | Cómo |
|---|---|---|
| Chat normal, leer, editar, buscar | `nvidia/nemotron-3-ultra-550b-a55b:free` vía OpenRouter (0 €) | por defecto |
| Respaldo automático cuando el gratis devuelve 429 | `deepseek-flash` | `fallback_providers` |
| Desarrollo pesado: refactor multi-archivo, arquitectura, depurar algo difícil | `deepseek-v4-pro` | `delegation.model` + `delegation.provider` en config, o `delegate_task` |
| Redacción no urgente (solo con RAM libre) | `gemma4:12b` local (Ollama) | `hermes chat -q "..." --oneshot --provider ollama --model gemma4:12b` |

- **Subagentes:** `delegation.provider = deepseek` y `delegation.model = deepseek-v4-pro`. Verificado:
  la sesión del hijo se registra como `deepseek-v4-pro` en `state.db`. Ojo: un hijo trivial ya gasta
  ~11k tokens de prompt, así que **se delega solo lo pesado**, no tareas de un paso.
- **Local:** `providers.ollama.base_url = http://127.0.0.1:11434/v1`. **Antes de prometer un job
  local, comprobar que el modelo cabe**: `free -h` frente al tamaño del modelo (un 12B ronda 9 GB de
  RAM). Si no cabe no da error: el runner se queda sin memoria y la petición **se cuelga** minutos
  sin devolver nada — hay que matarla a mano. Con RAM de sobra, `gemma4:12b` en CPU da ~3 tok/s: una
  respuesta trivial tarda minutos y un informe de 450 palabras, ~10. Para el chat, nunca; para un
  cron semanal sin prisa, sí. `deepseek-v4-pro` razona antes de contestar: con `max_tokens` bajo
  devuelve contenido vacío y `finish_reason=length`.
- **No hay router automático por dificultad en Hermes.** Hay tres ranuras (principal, subagentes,
  invocación con `--provider`/`--model`); elegir cuál usar es decisión del agente en cada turno.

### OpenRouter gratis: cómo se cambia sin romper nada

- **La clave va en `~/.hermes/.env`** como `OPENROUTER_API_KEY` (archivo en `600`), nunca en
  `config.yaml`. Se comprueba viva con `curl -s https://openrouter.ai/api/v1/key -H "Authorization:
  Bearer $OPENROUTER_API_KEY"`: devuelve el límite y el gasto de la propia clave.
- **`hermes config set model.provider openrouter` borra `model.base_url`** heredado del proveedor
  anterior y lo avisa en la salida. Es correcto: OpenRouter resuelve su endpoint solo, no hay que
  volver a ponerlo. Por eso el cambio de proveedor se hace ANTES que el de `model.default`.
- **`model.default` lleva el id completo con sufijo**: `hermes config set model.default
  "nvidia/nemotron-3-ultra-550b-a55b:free"`. El alias (`free`, `free-big`) se crea aparte con
  `hermes config set model.aliases.free openrouter/<id>` y sirve para `/model free` en caliente.
- **Cadena de respaldo en una línea**:
  `hermes config set fallback_providers '[{"provider":"deepseek","model":"deepseek-flash"}]'` y se
  comprueba con `hermes fallback list`. `hermes fallback add` es un selector interactivo: inútil
  desde una sesión de agente.
- **Los cron con modelo heredan el principal**, así que bajar el principal a gratis abarata de golpe
  todos los jobs agénticos sin tocar `jobs.json`. En cambio `delegation.model` está fijado aparte y
  **no hereda la cadena de respaldo** (un dueño fijado nunca toma prestada la cadena): si se fija a
  un modelo gratis, se queda sin red y un 429 lo mata.
- **Un modelo gratis no se promete sin probarlo con herramientas**: `hermes chat -q "Ejecuta date y
  dime la hora"` — si responde con tool calls y la hora real, sirve para agente. Verificado así:
  `nemotron-3-ultra-550b-a55b:free` responde en ~6 s con 2 tool calls y coste 0; `ling-3.2-flash:free`
  devuelve 429 del proveedor de forma intermitente, así que vale como alias secundario, no como
  principal.
- **Cupo real del gratis**: ~50 peticiones/día (1.000 si la cuenta ha comprado 10 $ alguna vez). Da
  para el chat diario; una sesión larga con muchas herramientas lo agota. Decirlo antes de que el
  usuario se choque con el 429, no después.
- **Las tareas auxiliares no heredan un modelo utilizable.** `auxiliary.vision`, `auxiliary.web_extract`
  y `auxiliary.compression` resuelven su propio modelo con `provider: auto`, que toma el principal: si
  el principal es un modelo de texto, `vision_analyze` falla con «No LLM provider configured for
  task=vision». Al bajar el principal a gratis hay que fijar aparte la visión con un modelo multimodal
  (`hermes config set auxiliary.vision.provider openrouter` + `auxiliary.vision.model <modelo-vl>`),
  y comprobar que ese modelo entra en el cupo: los gratis por día se comparten entre chat y auxiliares.
- **Límite de la clave ≠ saldo de la cuenta.** `/api/v1/key` devuelve `limit_usd` de la clave y por
  separado el saldo real. Una clave con límite 1 $ y saldo 0 responde **402** en cuanto se pide un
  modelo de pago («can only afford N tokens»), así que el tope de la clave no es una reserva de
  crédito: sirve para acotar el gasto, no para habilitarlo.
- **Con la visión hospedada caída hay un VLM local para revisar imágenes.** `ollama pull moondream`
  (1,7 GB) más una llamada a `http://127.0.0.1:11434/api/generate` con la imagen en base64,
  `stream: false` y `num_predict` ~200: describe la imagen en segundos en CPU. Basta para comprobar si
  una ilustración generada se reconoce o qué pone una captura; no sirve para OCR fino ni para medir
  contraste, y describe escenas de forma tosca — se usa como verificación, no como crítica de diseño.
- **Para leer texto (capturas de formularios, listas, ajustes), VLM gratis de OpenRouter, no moondream**:
  `python3 scripts/ocr_imagen.py <ruta> ["pregunta"]` — saca la transcripción literal de una captura
  enviada por chat. **El id del modelo de visión caduca** y entonces `vision_analyze` devuelve 404
  («no longer available on OpenRouter»): el script no fija ningún id, sino que pregunta a
  `/api/v1/models`, filtra `:free` con `image` en `architecture.input_modalities` y usa el primero que
  responda, así que un retirado se salta solo. Se pide «transcribe literalmente, sin resumir» porque
  estos modelos tienden a resumir la pantalla en vez de copiarla, y para un formulario o un menú el
  resumen pierde justo lo que hace falta (nombres de campos, límites de caracteres, numeración).
  Servido así se lee una captura en segundos y sin coste; el arreglo de fondo —fijar
  `auxiliary.vision.provider`/`model`— se hace aparte, en `config.yaml`.

### Saber qué modelo está contestando de verdad

«¿Por qué me está cobrando DeepSeek si tengo OpenRouter puesto?» se contesta con datos, no leyendo
`config.yaml`: la configuración puede decir «gratis» mientras la sesión lleva horas en el respaldo,
porque **el fallback es pegajoso** —el primer 429 cambia el modelo de la sesión y ya no vuelve solo—.

```bash
cd ~/.hermes && python3 - <<'EOF'
import sqlite3
c = sqlite3.connect('state.db')
for r in c.execute("""select model, billing_provider, sum(api_call_count), sum(input_tokens), sum(output_tokens)
                   from session_model_usage group by model, billing_provider
                   order by sum(api_call_count) desc limit 10"""):
    print(r)
EOF
```

- **`session_model_usage`** es la tabla que manda: modelo real, proveedor que factura y número de
  llamadas. Un `deepseek-flash` con miles de llamadas frente a dos del gratis es la respuesta entera.
- **`sessions.model` + `messages`** da el modelo de los últimos turnos, que es lo que se está usando
  ahora mismo.
- **Los saldos, por API**: `api.deepseek.com/user/balance` con `DEEPSEEK_API_KEY` (devuelve
  `total_balance`) y `openrouter.ai/api/v1/key` + `/api/v1/credits` (límite de la clave, gasto y
  crédito comprado).
- **El diagnóstico va en ese orden**: config → uso por sesión → saldo. Invertirlo produce la respuesta
  equivocada más común («está bien configurado, será cosa del proveedor») cuando lo que pasa es que el
  cupo diario se agotó a media mañana.

## Cron scripts on this machine

- A `script` for a cron job must live in `~/.hermes/scripts/` and be referenced by bare filename:
  absolute paths and symlinks are rejected (`escapes via traversal`). The script cannot take
  arguments, so the default behaviour (no argv) must be the collecting step.
- **Dos modos en el mismo script = envoltorio, no argumentos.** Para tener «recolectar con modelo» y
  «informe sin modelo» se crea un envoltorio de tres líneas que importa el módulo y llama a la
  función del segundo modo (`pf_report.py` → `import pf_daily; pf_daily.report()`), con
  `sys.path.insert(0, str(Path(__file__).resolve().parent))` delante. Ese envoltorio es el `script`
  del job `no_agent`; el job con modelo usa el recolector. Un script con `if __name__` que mira
  `sys.argv` sirve para la terminal, no para cron.
- The script must resolve its own data with absolute paths (`Path.home()/...`); it does not inherit
  the job's `workdir` for relative paths.
- **Report jobs, en tres niveles según la forma del informe:**
  1. **Agéntico — nunca.** Un job de 40 turnos que reenvía el contexto cada vez cuesta ~500k tokens
     de prompt; con recolector determinista y una llamada baja a ~30k (`sf_daily.py`, `ir_collect.py`).
  2. **Recolector + una llamada:** cuando el texto que hay que escribir no se puede plantillar
     (elegir ideas, juzgar viabilidad, redactar un análisis).
  3. **Script puro con `no_agent: true`:** cuando el informe es fórmula sobre datos — "cartera, riesgo,
     rango, punto flojo, acción". El script redacta y su stdout se entrega tal cual: 0 tokens, ~2 s,
     y por construcción no puede inventar cifras. Medido: `pf_report.py`/`tr_report.py` pasaron de
     11 llamadas / 16.400 tokens / 44 s a **1,98 s y 0 tokens** sin perder contenido.
- **El bucle de verificación es el coste oculto.** Un `check` que el modelo debe hacer pasar
  (`portfolio.py check`, `trade.py check-brief`) añade 2-4 llamadas por reintento: si el informe se
  puede plantillar, se elimina el modelo y con él la verificación. Si no, se le dan los números
  exactos en el prompt y se le prohíbe redondear.
- **Un job silencioso necesita latido, o el silencio miente.** Con `no_agent`, stdout vacío no envía
  nada: «no avisa» no distingue «todo bien» de «el script se rompió». Patrón:
  1. `hb.mark("<job>", "ok"|"skip"|"fail")` en `~/.hermes/scripts/hb.py`: escritura atómica sobre
     `state/heartbeats.json` con historial. **Solo lo llama el script que cierra el trabajo**, nunca
     el modelo: «terminó sin error» no es «terminó bien». `skip` cubre el festivo o el día sin datos
     nuevos —el job corrió y decidió no publicar, y eso también es prueba de vida—.
  2. El comprobador (`watchdog.py`) **calcula la última ejecución esperada desde el calendario del
     job** (días de la semana + hora) y compara el latido con ella. Nada de márgenes fijos: un margen
     de 60 h en un job de lunes a viernes salta el lunes a las 05:00, antes de que le toque, y las
     falsas alarmas enseñan a ignorar las reales.
  3. **El vigilante no puede ser un cron de Hermes**: si el planificador muere, el vigilante muere
     con él. Va en un timer de systemd de usuario (`~/.config/systemd/user/<name>.timer`,
     `systemctl --user enable --now`,     `loginctl enable-linger` para que corra sin sesión abierta) y
     envía por la API de Telegram directamente con el token de `.env`, sin pasar por Hermes.
     **En esta máquina las alertas están silenciadas por decisión de Jorge (nov-2026):** el servicio
     ejecuta `watchdog.py` sin `--notify`, así que sigue comprobando y escribiendo en
     `journalctl --user -u watchdog-latidos.service` pero no manda nada. No reactivarlo «por
     seguridad» sin que lo pida; si lo pide, se devuelve `--notify` al `ExecStart` y
     `systemctl --user daemon-reload`.
  4. Sembrar los latidos al montarlo (correr cada script una vez) o el vigilante alerta de todos.
  5. `watchdog.py --simulate <job>` retira un latido, comprueba que la alerta sale y lo restaura: es
     la única forma de probar el camino de alerta sin romper un job real.
  Un `no_agent` que sale con código distinto de 0 ya alerta solo; el silencio solo vale para exit 0
  sin hallazgos. Un latido ausente pesa más que una alerta perdida: un vigilante roto da falsa
  tranquilidad, que es peor que no tenerlo.
- **`enabled_toolsets` vacío o ausente significa TODAS las herramientas, shell incluido.** Un job que
  solo redacta a partir de los datos que ya le dejó su script no necesita ninguna (`[]`); uno que
  escribe un fichero necesita `["file"]` y nada más. Auditar siempre los jobs que leen contenido
  externo (noticias, webs, feeds): el prompt injection entra por ahí y ningún escáner de skills lo
  cubre. En esta máquina tres jobs de noticias tenían el juego completo de herramientas sin
  necesitarlo.
- **`["file"]` no está limitado por rutas.** Es el mismo usuario: puede leer `.env` aunque esté en
  `600` y escribir en `~/.hermes/scripts/` o en `cron/jobs.json`. Bajar de «todas» a `file` reduce el
  riesgo, no lo cierra; y un job que escribe un JSON junto a scripts que luego se ejecutan es una
  cadena de ejecución. Si el job no lee ni escribe nada, `[]`. La separación real —herramienta con
  raíces permitidas o correr el job con otro usuario— no existe por defecto en Hermes: se propone y
  la decide el dueño.
- **Degradar a script puro también es seguridad, no solo coste.** Si el informe es fórmula sobre
  datos y el job lee contenido externo, quitarle el modelo elimina de golpe la puerta de inyección,
  el marcador y el job de cierre. El factor de noticias del informe de acciones no tenía efecto
  medible y era el único camino por el que un titular ajeno entraba al sistema: con
  `--sentiment none` el job pasó de dos jobs más modelo a un script de segundos, y el titular
  envenenado se quedó sin puerta.
- **Cerrar sin darle shell al modelo: marcador + job aparte.** Si el modelo ejecuta el paso final,
  puede tocar el sistema; si un segundo job cierra por reloj, hay carrera y puede publicar con datos
  viejos. Solución: el modelo escribe su JSON **y un marcador `ready_<fecha>`** con toolset
  `["file"]`; un job `no_agent` a los cinco minutos valida el contrato (tipos y rangos exactos) y
  cierra, y si falta el marcador **avisa del fallo** en vez de publicar. El marcador lleva la fecha en
  el nombre y **se borra al consumirlo**: si uno viejo sigue en disco, valida el informe de otro día
  y publicas datos rancios con cara de nuevos.
- **Pausar un job exige dejar el motivo escrito.** `enabled: false` con `paused_reason: null` deja un
  agujero: semanas después ni el dueño ni el agente saben por qué paró y hay que reconstruirlo leyendo
  el historial de sesiones. Al pausar se anota el motivo y la condición para reanudarlo (acotar
  `enabled_toolsets`, cambiar el modelo, arreglar la fuente); al reanudar, qué cambió. Un job en pausa
  sin motivo es deuda que se paga en la siguiente pregunta.
- **Botón de pánico** (`~/.hermes/scripts/panic.py`): pausa todos los cron activos, guarda la lista en
  `state/panic.json` y `--resume` devuelve exactamente esos. `--dry-run` lista sin tocar nada; úsalo
  como prueba antes de confiar en él. Es el único mecanismo que no depende de que el agente responda.
- **Centinela de integridad** (`integrity.py`): sha256 de `config.yaml`, `cron/jobs.json`,
  `security/trusted.txt`, `skillguard.py`, `triage.py`, `risk_limits.json` y todos los scripts contra
  `state/integrity.json`; va en el mismo timer de systemd y avisa de cualquier cambio. **Detecta, no
  impide**: un proceso con escritura puede reescribir también la línea base, así que `--hashes` se
  manda en el parte semanal para compararlo con una copia de fuera de la máquina. Para impedir de
  verdad hace falta `chattr +i`, que exige root —en esta máquina `sudo` pide contraseña, así que lo
  ejecuta el dueño—; y **nunca** sobre `jobs.json` ni `config.yaml`: el planificador y `hermes config`
  los escriben y el candado los rompería.
- **Nadie vigila al vigilante.** Un timer de systemd arregla «Hermes muerto», no «portátil apagado»:
  si la máquina no está, tampoco llega la alerta. El mensaje semanal de estado (`weekly_alive.py`:
  jobs activos, tabla job → latido → horario con los puntos ciegos a la vista, y hashes) sirve como
  señal **si su ausencia se nota**; para detección real hace falta un ping externo (healthchecks.io u
  homólogo) al que el vigilante haga GET al terminar bien.
- **Validar la salida no es probar la inyección.** Un test que alimenta salidas mal formadas y
  comprueba que el validador las rechaza demuestra el contrato, no el comportamiento: la prueba real
  es correr el job con un titular/hostil envenenado y comparar antes y después qué ficheros tocó, si
  leyó `.env` y qué conexiones abrió.
