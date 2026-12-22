# Changelog

All notable changes to this project. Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- GitHub Actions workflow running the smoke suite on Python 3.11, 3.12 and 3.13.
- `factory --version`, and a startup check with a clear message when Python is older than 3.11.
- `Makefile` with the four commands used day to day (`test`, `doctor`, `validate`, `demo`).
- Issue and pull-request templates, `CONTRIBUTING.md`.

### Fixed
- README claimed Python 3.10+, but `lib/spec.py` and `lib/core.py` import `tomllib` (3.11+). The requirement is now stated as 3.11 and checked at startup.
- `doctor` reported Python 3.10 as enough for the same reason.

## [0.3.0] — 2026-12-10

### Added
- Write guardian: the implementer stage is stopped the moment it writes outside `files_owned`, instead of waiting for the post-hoc ownership gate.
- Cost per run in the ledger.
- Per-role permissions and model (`[agents.<role>]` in `factory.toml`).
- Review runs in an isolated context; independent specs run in parallel lanes, one writer per lane.

## [0.2.0] — 2026-11-24

### Added
- `manual` adapter for IDE agents (Antigravity, Android Studio, Cursor): prompts and markers live in `runs/<spec>/manual/`, outside the worktree.
- `AGENTS.md` with the four invariants any agent working on the repo must follow.
- Design department (`design = true` in a spec) and the Compose design skills under `skills/`.
- Windows support: `doctor` command, translated checks (`./gradlew` → `gradlew.bat`, `python3` → `python`), `lib/platform_compat.py`.

## [0.1.0] — 2026-10-31

### Added
- Core pipeline: departments, specs with `files_owned`, isolated git worktrees, deterministic gates, ledger (`state/`).
- Android stack: baseline, layer/module boundary gate, starter template and `factory scaffold`.
- Web stack: MVC department and quality gates.
- Product review department (`factory assess`) for proposals.
- Smoke suite (`tests/smoke.sh`) that runs offline with `FACTORY_STUB=1`.
- MIT license.
