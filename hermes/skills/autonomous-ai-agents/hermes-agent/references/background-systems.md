# Durable & Background Systems

Four systems run alongside the main conversation loop. Quick reference
here; full developer notes live in `AGENTS.md`, user-facing docs under
`website/docs/user-guide/features/`.

### Delegation (`delegate_task`)

Spawn a subagent with an isolated context + terminal session.

- **Single:** `delegate_task(goal, context)`.
- **Batch:** `delegate_task(tasks=[{goal, ...}, ...])` runs children in
  parallel, capped by `delegation.max_concurrent_children` (default 3).
- **Background:** `delegate_task(background=true)` returns a handle
  immediately and keeps the parent loop going; the child's result
  re-enters the conversation as a new turn when it finishes.
- **Roles:** `leaf` (default; cannot re-delegate) vs `orchestrator`
  (can spawn its own workers, bounded by `delegation.max_spawn_depth`).
- **Not durable.** A backgrounded child is still process-local — if the
  parent process exits, the child is lost. For work that must outlive
  the process, use `cronjob` or
  `terminal(background=True, notify_on_complete=True)`.

Config: `delegation.*` in `config.yaml`.

### Cron (scheduled jobs)

Durable scheduler — `cron/jobs.py` + `cron/scheduler.py`. Drive it via
the `cronjob` tool, the `hermes cron` CLI (`list`, `add`, `edit`,
`pause`, `resume`, `run`, `remove`), or the `/cron` slash command.

- **Schedules:** duration (`"30m"`, `"2h"`), "every" phrase
  (`"every monday 9am"`), 5-field cron (`"0 9 * * *"`), or ISO timestamp.
- **Per-job knobs:** `skills`, `model`/`provider` override, `script`
  (pre-run data collection; `no_agent=True` makes the script the whole
  job), `context_from` (chain job A's output into job B), `workdir`
  (run in a specific dir with its `AGENTS.md` / `CLAUDE.md` loaded),
  multi-platform delivery.
- **Invariants:** 3-minute hard interrupt per run, `.tick.lock` file
  prevents duplicate ticks across processes, cron sessions pass
  `skip_memory=True` by default, and cron deliveries are framed with a
  header/footer instead of being mirrored into the target gateway
  session (keeps role alternation intact).

#### Collector-script digests (feed → facts → report)

The pattern that works for recurring "what's new in X" jobs: a script
collects and writes deterministic artifacts, the agent only writes prose.

1. **Script placement is not free.** `script` takes a bare filename and
   must resolve to a real file inside `$HERMES_HOME/scripts/`. Absolute
   paths and symlinks are both refused (`Script path escapes the scripts
   directory via traversal`) — copy the collector there, and keep the
   canonical copy in the project dir if you iterate on it.
2. **Resolve output dirs from `$HOME` or an env var, never `__file__`.**
   The deployed copy lives in `scripts/`, so `__file__`-relative paths
   silently write the digest somewhere nobody reads.
3. **stdout is the run context.** Print the artifact itself (the digest
   markdown), not `"OK: 40 items"`; also write `facts.json` next to it
   so the agent can verify any number it wants to quote.
4. **Deterministic facts, agent-written prose.** Numbers, ids and links
   come from the artifact; the prompt forbids inventing figures and
   caps the length. Cheap model, no hallucinated stats.
5. **Dedupe in the collector** (`seen.json`, capped so it can't grow
   forever) or a daily digest re-reports yesterday's top items.
6. **Ranking beats recency.** Sorting a public hub by `createdAt`
   returns empty test repos; derive "new" from the trending/ranking
   list filtered by a date window with a minimum engagement floor.
7. **For conversational briefings** set `continuity: true` (each run
   sees its own last output) and `attach_to_session: true` (the user can
   reply to the report and the agent has it in context), `deliver:
   origin`.
8. **Fire it once with `action="run"` right after creating** — a broken
   collector should fail now, in front of you, not at 8:30 tomorrow.

#### Alert jobs: silence unless something is real

For audits, watchdogs and "tell me if something breaks" jobs the default
output is nothing.

1. **No news is `[SILENT]`.** Instruct the prompt to answer with exactly
   `[SILENT]` (literal token) and nothing else when the run is clean — never
   a "todo bien" message. Silence *is* the all-clear, and it is what makes
   the channel trustworthy when it does speak.
2. **Cut false positives in the collector, not in the prose.** A job that
   reports 24 of 69 items every day gets muted, and then misses the one that
   mattered. Filter and dedupe in the script, and only let the agent write
   about what survived. A scanner's raw risk score is not severity: name the
   field (verdict, threshold) that is allowed to trigger the alert, and tell
   the prompt not to quote the raw score as if it were the danger.
3. **Say what to do.** Each alert carries the concrete next action and the
   path/URL of the evidence; an alert without an action is noise with a
   timestamp.
4. **Prove the silent path works** by firing the job with a clean input, not
   only with a dirty one.

User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/cron

#### «¿Por qué se paró ese job?» — reconstruirlo sin adivinar

Cuando el usuario pregunta qué pasó con un cron, la respuesta está en disco y se recoge en este
orden, de fuera hacia dentro (todo bajo `$HERMES_HOME`):

1. **`cron/jobs.json`** — un job pausado tiene `enabled: false`, `state: "paused"` y `paused_at`.
   Si `paused_reason` es `null`, **no hay motivo guardado**. En el mismo registro: `last_status`,
   `last_error`, `failure_streak` (0 = nunca falló), `last_run_at`, `last_dispatch.lateness_seconds`
   y `next_run_at` (congelado en el pasado = en pausa, no roto).
2. **`cron/output/<job_id>/`** — los informes entregados, con la fecha en el nombre: enseñan qué
   producía el job y si el último día ya era flojo (un «otro día sin nada» repetido es la prueba de
   que el coste no compraba valor).
3. **`cron/usage_audit.jsonl`** — filtrar por `job_id` da prompt y completion por ejecución. Es la
   prueba del gasto: un job agéntico ronda 30-80k de prompt por día; el mismo informe con recolector
   y una llamada, 6-8k.
4. **`logs/errors.log`** — `grep cron_<job_id>_` muestra los fallos de herramienta de cada corrida.
   Ojo: un `BLOCKED: command flagged as dangerous` **no** tumba el run (el modelo sigue sin ese paso),
   así que un job con `last_status: ok` puede llevar semanas haciendo de menos.
5. **`session_search`** por el nombre del job — la conversación donde se pausó suele tener el motivo
   aunque el JSON no lo tenga.

Al reanudar, no reponer el mismo job: si gastaba 40k de prompt al día, se convierte antes al patrón de
arriba (recolector + una llamada, o script puro). Reanudar tal cual repone el gasto y el problema de
seguridad que motivó la pausa.

**La regla que se deriva:** al pausar, escribir en el job el motivo y la condición para reanudarlo.
Un `paused_reason: null` convierte la siguiente pregunta en una arqueología de cinco pasos.


### Curator (skill lifecycle)

Background maintenance for agent-created skills. Tracks usage, marks
idle skills stale, archives stale ones, keeps a pre-run tar.gz backup
so nothing is lost.

- **CLI:** `hermes curator <verb>` — `status`, `usage`, `run`, `pause`,
  `resume`, `pin`, `unpin`, `archive`, `restore`, `list-archived`, `prune`,
  `backup`, `rollback`.
- **Slash:** `/curator <subcommand>` mirrors the CLI.
- **Scope:** only touches skills with `created_by: "agent"` provenance.
  Bundled + hub-installed skills are off-limits. **Never deletes** —
  max destructive action is archive. Pinned skills are exempt from
  every auto-transition and every LLM review pass.
- **Cost:** the deterministic inactivity/prune sweep runs for free. The
  aux-model "consolidate overlapping skills into umbrellas" pass is
  **off by default** — opt in with `curator.consolidate: true` or
  `hermes curator run --consolidate`. Routine background curation costs
  zero tokens.
- **Telemetry:** sidecar at `~/.hermes/skills/.usage.json` holds
  per-skill `use_count`, `view_count`, `patch_count`,
  `last_activity_at`, `state`, `pinned`.

Config: `curator.*` (`enabled`, `interval_hours`, `min_idle_hours`,
`stale_after_days`, `archive_after_days`, `backup.*`).
User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/curator

### Kanban (multi-agent work queue)

Durable SQLite board for multi-profile / multi-worker collaboration.
Users drive it via `hermes kanban <verb>`; dispatcher-spawned workers
see a focused `kanban_*` toolset gated by `HERMES_KANBAN_TASK`, and
orchestrator profiles can opt into the broader `kanban` toolset. Normal
sessions still have zero `kanban_*` schema footprint unless configured.

- **CLI verbs (common):** `init`, `create`, `list` (alias `ls`),
  `show`, `assign`, `link`, `unlink`, `comment`, `complete`, `block`,
  `unblock`, `archive`, `tail`. Less common: `watch`, `stats`, `runs`,
  `log`, `dispatch`, `daemon`, `gc`.
- **Worker/orchestrator toolset:** `kanban_show`, `kanban_complete`,
  `kanban_block`, `kanban_heartbeat`, `kanban_comment`, `kanban_create`,
  `kanban_link`; profiles that explicitly enable the `kanban` toolset
  outside a dispatcher-spawned task also get `kanban_list` and
  `kanban_unblock` for board routing.
- **Dispatcher** runs inside the gateway by default
  (`kanban.dispatch_in_gateway: true`) — reclaims stale claims,
  promotes ready tasks, atomically claims, spawns assigned profiles.
  Auto-blocks a task after `failure_limit` consecutive spawn failures
  (default 2; configurable via `kanban.failure_limit` or per-task
  `max_retries`).
- **Isolation:** board is the hard boundary (workers get
  `HERMES_KANBAN_BOARD` pinned in env); tenant is a soft namespace
  within a board for workspace-path + memory-key isolation.

User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban
