# CLAUDE.md

This repository has two halves.

## 1. ai-factory (the factory itself)

An agentic software factory: departments produce a design briefing, specs fix which files each
stage may touch, work happens in an isolated git worktree, review runs in a clean context, and
**deterministic gates — not the model — decide** whether a change passes.

If you are going to change the factory, read [AGENTS.md](AGENTS.md) first. The four invariants
there are enforced by the pipeline: one writer, `files_owned`, gates decide, human merge.
Docs: [README.md](README.md), [CHANGELOG.md](CHANGELOG.md), [CONTRIBUTING.md](CONTRIBUTING.md).

```bash
python bin/factory doctor          # what is missing on this machine
bash tests/smoke.sh               # 43 checks, offline, no tokens (use make test)
python bin/factory validate --plan
python bin/factory run <spec>     # uses [agents.*] from factory.toml
```

On Windows: `python bin\factory …` (no shebang), run the smoke suite from Git Bash or WSL, and
keep the clone path short (`C:\dev\ai-factory`).

## 2. hermes/ (the toolkit exported from the Hermes agent)

`hermes/skills/` holds Agent Skills (a `SKILL.md` plus optional `references/`, `scripts/`,
`templates/`), `hermes/scripts/` the Python scripts behind the scheduled jobs, `hermes/projects/`
two standalone projects (the Florida sales-tax site generator and the job-search tracker), and
`hermes/config/` the agent configuration and the job schedule.

Read [hermes/README.md](hermes/README.md) for the index and for how to use it from Claude Code
on Windows. Short version: before a task, look for a matching skill and read its `SKILL.md`;
scripts are plain Python 3.11+ (standard library unless noted) and take paths from
`~/.hermes` — on Windows create `%USERPROFILE%\.hermes\` or edit the constant at the top.

Secrets are **not** in this repository. Scripts that need keys read them from `~/.hermes/.env`.
