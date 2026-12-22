# Hermes toolkit — exported for Claude Code

Everything the Hermes agent on the Ubuntu laptop was configured with, copied here so the same
material can be used from Claude Code on Windows. Nothing here is required to run ai-factory; it
lives in the same repository because that is the repository Claude Code opens.

```
hermes/
  skills/      Agent Skills (SKILL.md + references/scripts), the agent's procedural memory
  scripts/     the Python scripts behind the scheduled jobs and one-off tools
  projects/    standalone projects that were built with the same tooling
  config/      the agent's config and the list of scheduled jobs, for reference
```

## How Claude Code should use this

1. **Before a task, look for a skill.** Each directory under `skills/` is an Agent Skill: a
   `SKILL.md` with YAML frontmatter (`name`, `description`) and, in the same folder, optional
   `references/`, `scripts/`, `templates/`, `assets/`. Read `SKILL.md` first; open `references/`
   only when it points you there.
2. **Scripts are ordinary Python 3.11+**, standard library only unless the header says otherwise.
   They were written to run as cron jobs: each prints the message to deliver and nothing else.
   On Windows use `python` instead of `python3`.
3. **Paths.** Scripts use `pathlib.Path.home() / ".hermes"` for state and secrets. On Windows,
   either create `%USERPROFILE%\.hermes\` or edit the constant at the top of the script.
   Secrets are never stored in this repository: scripts read them from `~/.hermes/.env`.
4. **Config** in `config/hermes-config.yaml` is the agent's configuration (models, tools, cron
   delivery). Copy it as a reference, not as a drop-in file — it was written for a different
   runtime.

## skills/

| Folder | What it covers |
| --- | --- |
| `departments/` | The department router (finance, development, product, legal, employment, taxes) |
| `software-development/` | Kotlin/Compose rules, TDD, systematic debugging, GitHub, PR review, skill authoring |
| `creative/` | Design system, palettes, animation, SVG, infographics, vertical video, Manim, p5.js |
| `productivity/` | PDF, DOCX, XLSX, PowerPoint, Google Workspace, Notion, Airtable, Box, meeting notes |
| `research/` | arXiv, grounded citations, competitor monitoring, genealogy |
| `web/` | Recovering blocked pages, modern web guidance |
| `media/` | YouTube transcripts, GIF search, Jellyfin/Samba to TV, spectrograms |
| `email/` | Inbox triage, Himalaya CLI |
| `note-taking/` | Obsidian vault, second brain |
| `autonomous-ai-agents/` | Claude Code, Codex, OpenCode, Hermes itself, computer use |
| `social-media/`, `apple/`, `devops/`, `finance/`, `research/` | smaller, task-specific sets |
| `tramites-eeuu/`, `cuba-fuentes-oficiales/`, `clientes-locales-miami/` | US paperwork, Cuban official sources, selling to local Miami businesses |

Not copied: `caso-asilo-cuba` (a family legal case) and every `runs/` folder under
`departments/` (personal memos).

## scripts/

The scheduled jobs are listed in `config/cron-jobs.md`. The ones worth reading first:

- `job_radar.py` — daily Miami job radar (Android/mobile + office/IT support). Uses the
  `linkedin-search` CLI in `~/ai-job-search` through bun.
- `sam_radar.py` — daily SAM.gov tender radar for software NAICS codes (541511/541512/541519),
  public endpoint, no API key.
- `leads_digest.py` — daily digest of leads captured by the portfolio chat Worker.
- `ocr_img.py` — OCR of screenshots through OpenRouter free models.
- `sf_report.py`, `pf_report.py`, `tr_report.py`, `memo_check.py` — reporting scripts.

## projects/

- `projects/sitetax/` — the Florida sales tax calculator site: `build2.py` generates 76 static
  pages from `counties.json`, which `parse_dr15dss.py` extracts from the official DOR form
  `dr15dss_26.pdf`. Standard library for the builder; the parser needs `pymupdf`.
- `projects/job-search/` — `track.py` (application tracker), `harvest.py`, `cola.py`,
  `watch_careers.py` and `companies.py` for the job-search pipeline.

## Keeping it in sync

The source of truth is the Ubuntu laptop: `~/.hermes/skills` and `~/.hermes/scripts`. To refresh
this export:

```bash
rsync -a --exclude '.hub' --exclude '.archive' --exclude 'caso-asilo-cuba' \
      --exclude 'runs' --exclude '__pycache__' ~/.hermes/skills/ hermes/skills/
rsync -a --exclude '__pycache__' ~/.hermes/scripts/ hermes/scripts/
```
