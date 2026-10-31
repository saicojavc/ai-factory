from __future__ import annotations

import datetime
import json
import os
import pathlib
import tomllib

ROOT = pathlib.Path(os.environ.get("FACTORY_HOME") or pathlib.Path(__file__).resolve().parents[1]).resolve()


def cfg() -> dict:
    with open(ROOT / "factory.toml", "rb") as fh:
        return tomllib.load(fh)


def now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def ledger(event: dict) -> None:
    """Append one event to the audit trail. Never mutates, only appends."""
    path = ROOT / "state"
    path.mkdir(parents=True, exist_ok=True)
    payload = {"ts": now(), **event}
    with open(path / "ledger.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(payload, ensure_ascii=False) + "\n")


def read_ledger() -> list[dict]:
    p = ROOT / "state" / "ledger.jsonl"
    if not p.exists():
        return []
    out: list[dict] = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def rel(p) -> str:
    try:
        return str(pathlib.Path(p).resolve().relative_to(ROOT))
    except (ValueError, OSError):
        return str(p)


def repo_path(spec: dict) -> pathlib.Path:
    raw = spec.get("repo") or cfg().get("factory", {}).get("default_repo")
    if not raw:
        raise SystemExit("error: spec has no 'repo' and factory.toml has no default_repo")
    p = pathlib.Path(str(raw)).expanduser()
    return p if p.is_absolute() else (ROOT / p).resolve()


def role_cfg(role: str) -> dict:
    c = cfg()
    agents = c.get("agents", {})
    return dict(agents.get(role, {}))


def adapter_cmd(name: str) -> list[str]:
    c = cfg()
    entry = c.get("adapters", {}).get(name, {})
    cmd = entry.get("cmd")
    if not cmd:
        raise SystemExit(f"error: no adapter named {name!r} in factory.toml")
    return list(cmd)
