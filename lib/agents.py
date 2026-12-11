from __future__ import annotations

import json
import os
import subprocess
import time

import core


def _env(extra: dict | None = None) -> dict:
    env = os.environ.copy()
    env.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    if extra:
        env.update({k: str(v) for k, v in extra.items()})
    return env



def _tokens_est(prompt_text: str, out: str) -> int:
    """Estimación gruesa: ~4 caracteres por token. Sirve para saber qué rol se come
    el presupuesto, no para facturar."""
    return max(0, (len(prompt_text) + len(out)) // 4)


def build_cmd(name: str, rc: dict, prompt_path, timeout: int) -> list[str]:
    """Construye el argv del adaptador. Separado de `call` para poder probarlo sin
    lanzar procesos: modelo, herramientas y permisos por rol."""
    base = core.adapter_cmd(name)
    with open(prompt_path, "r", encoding="utf-8") as fh:
        prompt_text = fh.read()
    cmd = list(base)
    if name == "hermes":
        if rc.get("model"):
            cmd += ["-m", str(rc["model"])]
        if rc.get("toolsets"):
            cmd += ["-t", str(rc["toolsets"])]
        cmd += ["--query-file", str(prompt_path), "-Q",
                "--max-turns", str(rc.get("max_turns", 40)),
                "--run-budget", str(timeout)]
        # Permisos: sin `--yolo` el CLI pide aprobación y un run desatendido se cuelga,
        # así que cada rol lo declara explícitamente. Por defecto, no.
        if rc.get("yolo"):
            cmd += ["--yolo"]
    else:
        if rc.get("model"):
            cmd += ["--model", str(rc["model"])]
        if rc.get("permission_mode"):
            cmd += ["--permission-mode", str(rc["permission_mode"])]
        if rc.get("allowed_tools"):
            cmd += ["--allowedTools", str(rc["allowed_tools"])]
        if rc.get("disallowed_tools"):
            cmd += ["--disallowedTools", str(rc["disallowed_tools"])]
        if rc.get("yolo"):
            cmd += ["--dangerously-skip-permissions"]
        cmd += [prompt_text]
    cmd += [str(x) for x in rc.get("extra_args", [])]
    return cmd


def call(role: str, prompt_path, cwd, ctx: dict, timeout: int | None = None) -> dict:
    """Run one department. Returns {ok, adapter, duration_s, exit_code, output}."""
    rc = core.role_cfg(role)
    name = rc.get("adapter", "hermes")
    if os.environ.get("FACTORY_STUB") == "1":
        name = "stub"
    timeout = int(timeout or rc.get("timeout_s", 600))
    started = time.time()

    if name == "stub":
        ok, out = _stub(role, cwd, ctx)
        return {"ok": ok, "adapter": "stub", "duration_s": round(time.time() - started, 1),
                "exit_code": 0 if ok else 1, "output": out, "tokens_est": 0}

    if name == "manual":
        return _manual(role, prompt_path, cwd, ctx, timeout, started)

    cmd = build_cmd(name, rc, prompt_path, timeout)
    try:
        proc = subprocess.run(cmd, cwd=str(cwd), env=_env({"FACTORY_SPEC": ctx.get("spec", {}).get("id", "")}),
                              capture_output=True, text=True, timeout=timeout)
        out = (proc.stdout or "") + (("\n[stderr]\n" + proc.stderr) if proc.stderr else "")
        return {"ok": proc.returncode == 0, "adapter": name, "duration_s": round(time.time() - started, 1),
                "exit_code": proc.returncode, "output": out,
                "tokens_est": _tokens_est(prompt_text, out)}
    except subprocess.TimeoutExpired as exc:
        return {"ok": False, "adapter": name, "duration_s": round(time.time() - started, 1),
                "exit_code": 124, "output": f"timeout after {timeout}s\n{(exc.stdout or '')[:2000]}",
                "tokens_est": _tokens_est(prompt_text, "")}
    except FileNotFoundError as exc:
        return {"ok": False, "adapter": name, "duration_s": 0.0, "exit_code": 127, "output": f"adapter not found: {exc}"}


def _manual(role: str, prompt_path, cwd, ctx: dict, timeout: int, started: float) -> dict:
    """Adaptador para agentes de IDE (Antigravity, Android Studio, Cursor...).

    No lanza ningún proceso: deja el prompt en el worktree y espera a que un humano
    (o el agente del IDE, siguiendo AGENTS.md) escriba el marcador de fin.

    Contrato:
      <cwd>/.factory/manual/<role>-prompt.md   el encargo, ya montado por el pipeline
      <cwd>/.factory/manual/<role>-done.json   {"ok": true, "notes": "..."} — lo escribe el agente
                                               al terminar; sin este fichero el stage no avanza
    """
    import pathlib
    import json as _json

    box = pathlib.Path(ctx.get("manual_dir") or (pathlib.Path(cwd) / ".factory" / "manual"))
    box.mkdir(parents=True, exist_ok=True)
    target = box / f"{role}-prompt.md"
    done = box / f"{role}-done.json"
    notes = box / f"{role}-notes.md"

    for stale in (done, notes):
        if stale.exists():
            stale.unlink()

    body = pathlib.Path(prompt_path).read_text(encoding="utf-8")
    header = (
        f"# Encargo manual: {role}\n\n"
        f"Un agente de IDE tiene que resolver esto. Al terminar, escribe\n"
        f"`{done.name}` en esta misma carpeta con `{{\"ok\": true, \"notes\": \"...\"}}`.\n"
        f"Mientras ese fichero no exista, el pipeline no avanza.\n\n---\n\n"
    )
    target.write_text(header + body, encoding="utf-8")

    print(f"[manual] encargo escrito en {target}")
    print(f"[manual] esperando {done} (timeout {timeout}s)")
    deadline = started + timeout
    while time.time() < deadline:
        if done.exists():
            try:
                payload = _json.loads(done.read_text(encoding="utf-8") or "{}")
            except Exception:
                payload = {"ok": True}
            if not isinstance(payload, dict):
                payload = {"ok": bool(payload)}
            ok = bool(payload.get("ok", True))
            out = f"manual adapter: {'done' if ok else 'rejected'}"
            if notes.exists():
                out += "\n\n" + notes.read_text(encoding="utf-8")[:4000]
            if payload.get("notes"):
                out += f"\n\nagent notes: {payload['notes'][:2000]}"
            return {"ok": ok, "adapter": "manual", "duration_s": round(time.time() - started, 1),
                    "exit_code": 0 if ok else 1, "output": out}
        time.sleep(2)

    return {"ok": False, "adapter": "manual", "duration_s": round(time.time() - started, 1),
            "exit_code": 124,
            "output": f"manual adapter: nadie escribió {done} en {timeout}s"}


def _stub(role: str, cwd, ctx: dict) -> tuple[bool, str]:
    """Deterministic no-LLM department, for testing the plumbing without tokens."""
    spec = ctx.get("spec", {})
    root = __import__("pathlib").Path(cwd)
    if role == "implement":
        made = []
        targets = list(spec.get("files_owned", [])) + list(spec.get("test_extra_files", []))
        for relpath in targets:
            p = root / relpath
            p.parent.mkdir(parents=True, exist_ok=True)
            if p.suffix == ".py":
                body = ('"""Stub generated by the factory stub adapter."""\n\n\n'
                        'def placeholder() -> str:\n    return "stub"\n')
            else:
                body = "stub\n"
            p.write_text(body, encoding="utf-8")
            made.append(relpath)
        for relpath, content in (spec.get("test_file_content") or {}).items():
            p = root / relpath
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            made.append(relpath)
        return True, "stub implemented: " + ", ".join(made)
    if role == "review":
        path = ctx.get("review_path")
        payload = {"verdict": "pass", "blockers": [], "notes": ["stub reviewer: no analysis performed"]}
        if path:
            open(path, "w", encoding="utf-8").write(json.dumps(payload, indent=2))
        return True, "stub review: pass"
    if role == "design":
        target = ctx.get("design_path")
        if target:
            t = __import__("pathlib").Path(target)
            t.parent.mkdir(parents=True, exist_ok=True)
            t.write_text("# Stub design brief\n\nNo design decisions (stub adapter).\n", encoding="utf-8")
            return True, "stub design brief written: " + str(target)
        return False, "stub design: design_path missing"

    if role == "spec":
        path = ctx.get("spec_path")
        if path:
            open(path, "w", encoding="utf-8").write(ctx.get("spec_template", ""))
        return True, "stub spec written"
    return True, f"stub: no-op for role {role}"
