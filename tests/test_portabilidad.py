#!/usr/bin/env python3
"""Pruebas de la capa de portabilidad: adaptador manual y departamento de diseño.

No usa modelos ni red. Se ejecuta desde tests/smoke.sh y también solo:
    FACTORY_STUB=1 python3 tests/test_portabilidad.py
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))

import agents  # noqa: E402

casos = 0
ok = 0


def verificar(nombre: str, cond: bool) -> None:
    global casos, ok
    casos += 1
    ok += 1 if cond else 0
    print(("  ok   " if cond else "  FAIL ") + nombre)


def manual(role: str, marker_after: float | None, payload: dict | None, timeout: int) -> tuple[dict, pathlib.Path]:
    tmp = pathlib.Path(tempfile.mkdtemp())
    prompt = tmp / "prompt.md"
    prompt.write_text("haz el trabajo", encoding="utf-8")
    wt = tmp / "wt"
    wt.mkdir()

    if marker_after is not None:
        def writer() -> None:
            time.sleep(marker_after)
            box = wt / ".factory" / "manual"
            box.mkdir(parents=True, exist_ok=True)
            (box / f"{role}-done.json").write_text(json.dumps(payload or {"ok": True}), encoding="utf-8")
        threading.Thread(target=writer, daemon=True).start()

    return agents._manual(role, prompt, wt, {}, timeout, time.time()), wt


def probar_manual() -> None:
    r, wt = manual("implement", 2, {"ok": True, "notes": "terminado"}, 20)
    verificar("manual: marcador escrito -> ok", r["ok"] is True and r["adapter"] == "manual")
    verificar("manual: deja el prompt en el worktree",
              (wt / ".factory" / "manual" / "implement-prompt.md").exists())

    r, _ = manual("review", 2, {"ok": False}, 20)
    verificar("manual: ok=false bloquea", r["ok"] is False and r["exit_code"] == 1)

    r, _ = manual("review", None, None, 2)
    verificar("manual: sin marcador -> timeout 124", r["ok"] is False and r["exit_code"] == 124)


def probar_design() -> None:
    tmp = pathlib.Path(tempfile.mkdtemp())
    repo = tmp / "repo"
    repo.mkdir()
    run = lambda *a, **k: subprocess.run(a, cwd=repo, capture_output=True, text=True, **k)  # noqa: E731
    run("git", "init", "-q")
    run("git", "config", "user.email", "t@t.t")
    run("git", "config", "user.name", "t")
    (repo / "x.txt").write_text("hola\n", encoding="utf-8")
    run("git", "add", ".")
    run("git", "commit", "-qm", "init")

    spec = tmp / "design.toml"
    spec.write_text(
        'id = "design-smoke"\n'
        'title = "Prueba design"\n'
        f'repo = "{repo}"\n'
        "design = true\n"
        'files_owned = ["x.txt"]\n'
        'intent = """Comprobar que el briefing de diseño se escribe antes de implementar y se '
        'inyecta en el prompt del implementador."""\n'
        "requirements = [\"design.md existe\"]\n"
        "[checks]\n"
        'commands = ["python3 -c \\"print(1)\\""]\n'
        "timeout_s = 60\n",
        encoding="utf-8",
    )
    env = {"FACTORY_STUB": "1", "PATH": "/usr/bin:/bin:/usr/local/bin"}
    proc = subprocess.run([sys.executable, str(ROOT / "bin" / "factory"), "run", str(spec)],
                          capture_output=True, text=True, env=env, timeout=180)
    out = ROOT / "runs" / "design-smoke"
    verificar("design: el run pasa con el stub", proc.returncode == 0)
    verificar("design: escribe runs/<spec>/design.md", (out / "design.md").exists())
    impl_prompt = out / "impl.prompt.md"
    verificar("design: el briefing entra en el prompt del implementador",
              impl_prompt.exists() and "Design brief (binding" in impl_prompt.read_text(encoding="utf-8"))


if __name__ == "__main__":
    probar_manual()
    probar_design()
    print(f"{ok}/{casos}")
    sys.exit(0 if ok == casos else 1)
