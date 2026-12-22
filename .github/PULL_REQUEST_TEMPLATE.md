## What this changes

<!-- One paragraph. If it touches a gate, say which one and what it now blocks. -->

## Checklist

- [ ] `bash tests/smoke.sh` passes locally (43 passed, 0 failed)
- [ ] No new third-party dependency in `lib/`
- [ ] If a new gate or rule was added, there is a test that fails when the gate is removed
- [ ] Docs updated (README / AGENTS.md / docs) when behaviour or requirements changed
- [ ] The change does not let a model grant itself more than `files_owned`
