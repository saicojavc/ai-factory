# Contributing

The factory is small on purpose: standard library only, no daemon, no database. Three rules keep it
that way.

## 1. A gate must not depend on the model

Anything that decides pass/fail is deterministic code in `lib/` or in a spec `[checks]` command. If a
new rule can be satisfied by the model saying it is satisfied, it is documentation, not a gate.

## 2. Every gate has a test that fails when the gate is removed

`tests/smoke.sh` runs with `FACTORY_STUB=1` — no model calls, no tokens. Add your case there or in
one of the `tests/test_*.py` files and wire it into the smoke script. A gate without a failing test is
a comment.

## 3. Nothing in `lib/` imports a third-party package

Python 3.11+ standard library only. If a feature seems to need a dependency, it probably belongs in a
spec `[checks]` command instead.

## Local run

```bash
./bin/factory doctor        # environment check (python, git, adapters, android sdk)
bash tests/smoke.sh         # full suite, offline, ~20s
./bin/factory validate --plan
```

`make test` runs the suite; `make demo` runs the bundled demo spec with the stub adapter.

## Changing the pipeline

- New department: `depts/<name>.md`, register it in `factory.toml` under `[agents.<name>]`, and add
  its stage in `lib/pipeline.py` with the files it may write.
- New stack: `lib/stack_<name>.py` plus a spec template under `specs/` and a fixture under
  `tests/`.
- New check: add it to the spec `[checks]` list; on Windows the command translation lives in
  `lib/platform_compat.py`.

## Pull requests

One concern per PR. Describe which gate (if any) the change affects and which test proves it still
bites. Fill in the checklist in the PR template.
