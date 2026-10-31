from __future__ import annotations

import pathlib
import re
import tomllib
import unicodedata

from core import ROOT, cfg

REQUIRED = ("id", "title", "intent", "repo", "files_owned", "checks")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,60}$")


def slug(text: str) -> str:
    s = unicodedata.normalize("NFKD", text.lower())
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:60].rstrip("-") or "spec"


def load(path: str | pathlib.Path) -> dict:
    p = pathlib.Path(path)
    if not p.is_absolute():
        p = ROOT / "specs" / p if (ROOT / "specs" / p).exists() else p
    with open(p, "rb") as fh:
        spec = tomllib.load(fh)
    spec["_path"] = str(p)
    return spec


def validate(spec: dict) -> list[str]:
    errs: list[str] = []
    for key in REQUIRED:
        if key not in spec:
            errs.append(f"missing key: {key}")
    if "id" in spec and not ID_RE.match(str(spec["id"])):
        errs.append("id must be lowercase-with-dashes, 2-61 chars")
    if not isinstance(spec.get("files_owned", []), list) or not spec.get("files_owned"):
        errs.append("files_owned must be a non-empty list (it is what keeps agents from colliding)")
    checks = spec.get("checks", {})
    if not isinstance(checks, dict) or not checks.get("commands"):
        stack = str(spec.get("stack") or "")
        profile = cfg().get("profiles", {}).get(stack, {}) if stack else {}
        if not (stack and profile.get("checks")):
            errs.append("checks.commands must list at least one verifiable command "
                        "(or set stack = \"android\" to inherit the profile's)")
    if isinstance(spec.get("intent", ""), str) and len(spec.get("intent", "")) < 20:
        errs.append("intent is too short to be testable — describe the desired outcome")
    return errs


def load_all() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for p in sorted((ROOT / "specs").glob("*.toml")):
        spec = load(p)
        out[str(spec.get("id") or p.stem)] = spec
    return out


def plan(specs: dict[str, dict]) -> list[list[list[str]]]:
    """Dependency levels; each level is split into lanes that cannot collide.

    Within a level, specs whose files_owned intersect must run in sequence,
    so they land in the same lane. Different lanes are parallel-safe.
    """
    pending = dict(specs)
    levels: list[list[list[str]]] = []
    done: set[str] = set()
    while pending:
        ready = [k for k, s in pending.items() if set(s.get("depends_on", [])) <= done]
        if not ready:
            raise SystemExit(f"error: circular or unsatisfiable depends_on among {sorted(pending)}")
        lanes: list[list[str]] = []
        lane_files: list[set[str]] = []
        for key in sorted(ready):
            files = set(pending[key].get("files_owned", []))
            for i, taken in enumerate(lane_files):
                if not (files & taken):
                    lanes[i].append(key)
                    lane_files[i] |= files
                    break
            else:
                lanes.append([key])
                lane_files.append(set(files))
        levels.append(lanes)
        for key in ready:
            done.add(key)
            pending.pop(key)
    return levels
