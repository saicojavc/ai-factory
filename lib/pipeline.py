from __future__ import annotations

import concurrent.futures
import json
import os
import pathlib
import subprocess
import time

import agents
import core
import gitx
import guard
import platform_compat
import spec as specmod
import stack_android
import stack_web


def _write(path, text: str) -> None:
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(text, encoding="utf-8")


def _spec_block(spec: dict) -> str:
    lines = [
        f"# SPEC {spec['id']} — {spec['title']}",
        "",
        "## Intent",
        spec.get("intent", "").strip(),
        "",
        "## Requirements (each one must end up observably true)",
    ]
    reqs = spec.get("requirements") or []
    lines += [f"{i}. {r}" for i, r in enumerate(reqs, 1)] or ["(none declared — treat intent as the requirement)"]
    lines += ["", "## Files you own (touch nothing else)"]
    lines += [f"- {f}" for f in spec.get("files_owned", [])]
    lines += ["", "## Checks that will be run by the factory (you do not decide the verdict)"]
    lines += [f"- `{c}`" for c in spec.get("checks", {}).get("commands", [])]
    return "\n".join(lines) + "\n"


def _prompt(dept_file: str, body: str, stack: str = "") -> str:
    base = (core.ROOT / "depts" / dept_file).read_text(encoding="utf-8")
    extra = ""
    if stack:
        frac = core.cfg().get("profiles", {}).get(stack, {}).get("conventions")
        if frac and (core.ROOT / frac).exists():
            extra = (core.ROOT / frac).read_text(encoding="utf-8").rstrip() + "\n\n---\n\n"
    return extra + base.rstrip() + "\n\n---\n\n" + body


def run_spec(spec_path, merge: bool | None = None) -> dict:
    cfg = core.cfg()
    gates = cfg.get("gates", {})
    spec = specmod.load(spec_path)
    errs = specmod.validate(spec)
    if errs:
        raise SystemExit("spec invalid:\n  - " + "\n  - ".join(errs))

    repo = core.repo_path(spec)
    if not repo.exists() or not gitx.is_repo(repo):
        raise SystemExit(f"error: {repo} is not a git repository")
    if gitx.is_dirty(repo):
        raise SystemExit(f"error: {repo} has uncommitted changes — commit or stash first "
                         f"(the factory integrates into the branch that is checked out)")

    base_branch = gitx.current_branch(repo)
    base_rev = gitx.head(repo)

    run_dir = core.ROOT / "runs" / spec["id"]
    n = 1
    while run_dir.exists():
        n += 1
        run_dir = core.ROOT / "runs" / f"{spec['id']}-{n}"
    wt = run_dir / "wt"
    branch = gitx.branch_name(f"{spec['id']}" + (f"-{n}" if n > 1 else ""))
    run_dir.mkdir(parents=True, exist_ok=True)

    stages: dict[str, dict] = {}
    stack = str(spec.get("stack") or "").lower()
    t0 = time.time()

    def stage(name: str, **data) -> None:
        stages[name] = {"stage": name, **data, "ts": core.now()}
        core.ledger({"event": "stage", "spec": spec["id"], "run": core.rel(run_dir), **stages[name]})

    gitx.worktree_add(repo, wt, branch, base_rev)
    stage("worktree", ok=True, branch=branch, base_rev=base_rev, base_branch=base_branch,
          worktree=core.rel(wt))

    # ---- department 0 (optional): design brief -----------------------------
    design_brief = run_dir / "design.md"
    if spec.get("design"):
        d_prompt = run_dir / "design.prompt.md"
        _write(d_prompt, _prompt(
            "design.md",
            _spec_block(spec)
            + f"\nWrite the design brief to this exact path: `{design_brief}`\n"
            + "Do not modify any file in the repository.\n",
            stack=stack))
        des = agents.call("design", d_prompt, wt,
                          {"spec": spec, "design_path": str(design_brief),
                           "manual_dir": str(run_dir / "manual")})
        _write(run_dir / "design.log", des["output"])
        brief_ok = bool(des["ok"] and design_brief.exists())
        stage("design", ok=brief_ok, adapter=des["adapter"], duration_s=des["duration_s"],
              brief=core.rel(design_brief) if design_brief.exists() else None)

    # ---- department 1: implement -------------------------------------------
    impl_prompt = run_dir / "impl.prompt.md"
    impl_body = _spec_block(spec)
    if design_brief.exists():
        impl_body += ("\n## Design brief (binding — follow it exactly)\n\n"
                      + design_brief.read_text(encoding="utf-8")[:12000] + "\n")
    _write(impl_prompt, _prompt("implementer.md", impl_body, stack=stack))
    # Hook de escritura: mientras el implementador trabaja, lo que toque fuera de
    # files_owned se revierte en el acto en vez de esperar al gate.
    guard_on = os.environ.get("FACTORY_NO_GUARD") != "1" and gates.get("enforce_guard", True)
    guardian = guard.FileGuard(wt, spec.get("files_owned", [])) if guard_on else None
    if guardian:
        guardian.start()
    try:
        impl = agents.call("implement", impl_prompt, wt,
                           {"spec": spec, "manual_dir": str(run_dir / "manual")})
    finally:
        incidentes = guardian.stop() if guardian else []
    _write(run_dir / "impl.log", impl["output"])
    stage("implement", ok=impl["ok"], adapter=impl["adapter"],
          duration_s=impl["duration_s"], exit_code=impl["exit_code"],
          tokens_est=impl.get("tokens_est"),
          log=core.rel(run_dir / "impl.log"))
    stage("guard", ok=not incidentes, incidents=incidentes)

    committed = None
    if impl["ok"]:
        if gitx.head(wt) == base_rev:
            committed = gitx.commit_all(wt, f"factory({spec['id']}): implement")
    impl_head = gitx.head(wt)
    produced = _safe(lambda: gitx.changed_files(wt, base_rev), [])
    no_changes = impl_head == base_rev or not produced
    stage("changes", ok=not no_changes, files=produced, head=impl_head, committed=committed)

    # ---- deterministic gate: file ownership --------------------------------
    owned = set(spec.get("files_owned", []))
    stray = [f for f in produced if f not in owned]
    if gates.get("enforce_ownership", True) and stray:
        stage("ownership", ok=False, stray=stray)
    else:
        stage("ownership", ok=True, stray=stray)

    # ---- deterministic gate: module / layer boundaries (android) -----------
    boundary_violations: list[dict] = []
    if stack == "android":
        boundary_violations = stack_android.violations(wt, produced, spec)
        stage("boundaries", ok=not boundary_violations, violations=boundary_violations,
              modules=stack_android.modules(wt))
    elif stack == "web":
        boundary_violations = stack_web.violations(wt, produced, spec)
        stage("boundaries", ok=not boundary_violations, violations=boundary_violations,
              modules=stack_web.modules(wt))

    # ---- department 2: review (clean context, optional) ---------------------
    # El revisor corre en el directorio del run, no en el worktree: recibe el diff como
    # texto y solo puede escribir review.json. Así no hay forma de que toque el repo.
    review_path = run_dir / "review.json"
    if spec.get("review", True) is False:
        verdict = {"verdict": "pass", "blockers": [], "notes": ["review skipped by spec"]}
        stage("review", ok=True, adapter="skipped", duration_s=0.0,
              verdict="pass", blockers=[], notes=verdict["notes"])
    else:
        review_body = (
            _spec_block(spec)
            + "\n## Diff under review\n\n```diff\n"
            + _safe(lambda: gitx.diff(wt, base_rev), "(diff unavailable)")
            + "\n```\n\n"
            + f"Write your verdict as JSON to this exact path: `{review_path}`\n\n"
            + 'Shape: {"verdict": "pass" | "block", "blockers": ["..."], "notes": ["..."]}\n'
            + "A blocker is only a correctness, security or unmet-requirement problem. Style goes in notes.\n"
            + "Do not modify any file in the repository.\n"
        )
        rev_prompt = run_dir / "review.prompt.md"
        _write(rev_prompt, _prompt("reviewer.md", review_body, stack=stack))
        rev = agents.call("review", rev_prompt, run_dir,
                          {"spec": spec, "review_path": str(review_path),
                           "manual_dir": str(run_dir / "manual")})
        _write(run_dir / "review.log", rev["output"])
        verdict = _read_review(review_path)
        stage("review", ok=rev["ok"], adapter=rev["adapter"], duration_s=rev["duration_s"],
              verdict=verdict["verdict"], blockers=verdict["blockers"], notes=verdict["notes"])

    # ---- deterministic gate: checks ---------------------------------------
    check_results = []
    checks_log = run_dir / "checks.log"
    lines = []
    commands = list(spec.get("checks", {}).get("commands", []))
    if not commands and stack == "android":
        commands = stack_android.default_checks(cfg)
    elif not commands and stack == "web":
        commands = stack_web.default_checks(cfg)
    profile_timeout = int(cfg.get("profiles", {}).get(stack, {}).get("timeout_s", 600))
    for cmd in commands:
        timeout = int(spec.get("checks", {}).get("timeout_s", profile_timeout))
        started = time.time()
        raw_cmd = cmd
        cmd = platform_compat.translate_check(cmd)
        try:
            proc = subprocess.run(cmd, shell=True, cwd=str(wt), capture_output=True,
                                  text=True, timeout=timeout,
                                  env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
            rc, out = proc.returncode, (proc.stdout or "") + (proc.stderr or "")
        except subprocess.TimeoutExpired:
            rc, out = 124, f"timeout after {timeout}s"
        dur = round(time.time() - started, 1)
        entry = {"cmd": cmd, "exit_code": rc, "duration_s": dur}
        if raw_cmd != cmd:
            entry["requested"] = raw_cmd
        check_results.append(entry)
        head = f"$ {cmd}" + (f"   (from: {raw_cmd})" if raw_cmd != cmd else "")
        lines.append(f"{head}\n[exit {rc}] {dur}s\n{out}\n")
    _write(checks_log, "\n".join(lines) or "(no checks defined)")
    checks_ok = all(c["exit_code"] == 0 for c in check_results) and bool(check_results)
    stage("checks", ok=checks_ok, results=check_results, log=core.rel(checks_log))

    # ---- gate --------------------------------------------------------------
    limit = int(gates.get("max_blockers", 0))
    passed = (
        impl["ok"] and not no_changes
        and stages.get("guard", {}).get("ok", True)
        and stages["ownership"]["ok"]
        and not boundary_violations
        and verdict["verdict"] == "pass"
        and len(verdict["blockers"]) <= limit
        and checks_ok
    )
    stage("gate", ok=passed, auto_merge=bool(cfg.get("factory", {}).get("auto_merge", False)))

    merged = None
    do_merge = cfg.get("factory", {}).get("auto_merge", False) if merge is None else merge
    if passed and do_merge:
        try:
            merged = gitx.merge(repo, branch, f"factory({spec['id']}): {spec['title']}")
            stage("integrate", ok=True, commit=merged, into=base_branch)
        except Exception as exc:  # noqa: BLE001
            stage("integrate", ok=False, error=str(exc))
    elif passed:
        stage("integrate", ok=True, integrated=False, branch=branch,
              note="human gate: branch left ready, nothing merged")

    result = {
        "spec": spec["id"],
        "title": spec["title"],
        "run": core.rel(run_dir),
        "branch": branch,
        "base_branch": base_branch,
        "base_rev": base_rev,
        "passed": passed,
        "merged": merged,
        "files": produced,
        "duration_s": round(time.time() - t0, 1),
        "stages": stages,
    }
    _write(run_dir / "result.json", json.dumps(result, indent=2, ensure_ascii=False))
    tokens = sum(int(st.get("tokens_est") or 0) for st in stages.values() if isinstance(st, dict))
    core.ledger({"event": "run", "spec": spec["id"], "passed": passed, "merged": merged,
                 "run": core.rel(run_dir), "duration_s": result["duration_s"],
                 "tokens_est": tokens,
                 "guard_incidents": len(stages.get("guard", {}).get("incidents") or []),
                 "files": produced})
    return result


def _safe(fn, default):
    try:
        return fn()
    except Exception:  # noqa: BLE001
        return default


def _read_review(path: pathlib.Path) -> dict:
    if not path.exists():
        return {"verdict": "block", "blockers": ["reviewer produced no review.json"], "notes": []}
    raw = path.read_text(encoding="utf-8").strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        raw = raw[raw.find("{"):]
    start, end = raw.find("{"), raw.rfind("}")
    if start == -1 or end == -1:
        return {"verdict": "block", "blockers": ["review.json is not valid JSON"], "notes": [raw[:400]]}
    try:
        data = json.loads(raw[start:end + 1])
    except json.JSONDecodeError as exc:
        return {"verdict": "block", "blockers": [f"review.json unparsable: {exc}"], "notes": []}
    return {
        "verdict": "pass" if str(data.get("verdict", "")).lower() == "pass" else "block",
        "blockers": [str(b) for b in data.get("blockers", [])][:20],
        "notes": [str(n) for n in data.get("notes", [])][:20],
    }


def run_all(merge: bool | None = None) -> list[dict]:
    specs = specmod.load_all()
    if not specs:
        raise SystemExit("no specs in specs/")
    levels = specmod.plan(specs)
    results = []
    for depth, lanes in enumerate(levels, 1):
        print(f"\n== level {depth}: {len(lanes)} lane(s), executed sequentially "
              f"(lanes are parallel-safe by file ownership) ==")
        def corre_lane(lane):
            salida = []
            for spec_id in lane:
                salida.append(run_spec(specs[spec_id]["_path"], merge=merge))
            return salida

        if len(lanes) > 1:
            # Las lanes tienen ficheros disjuntos por construcción (spec.plan), así que
            # pueden correr a la vez sin pisarse.
            with concurrent.futures.ThreadPoolExecutor(max_workers=len(lanes)) as ex:
                for salida in ex.map(corre_lane, lanes):
                    results.extend(salida)
        else:
            results.extend(corre_lane(lanes[0]) if lanes else [])
    return results
