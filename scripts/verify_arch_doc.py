#!/usr/bin/env python3
"""Contract gate for architecture documents.

Deterministic, no LLM. Verifies that a produced markdown doc is grounded in the real
repository instead of invented prose:

  1. the doc exists and reaches a minimum size;
  2. required sections (headings) are present;
  3. required literal tokens appear (real class / module names from the codebase);
  4. every Gradle module declared in settings.gradle.kts is mentioned;
  5. every repository-relative .kt/.kts path cited in backticks actually exists,
     and at least N of them are cited;
  6. no placeholder scaffolding left behind (TODO, TBD, <...>, "pendiente", lorem).

Usage: verify_arch_doc.py <repo_root> <contract.json>
Exit 0 = contract met, 1 = violations (printed one per line).
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

INCLUDE_RE = re.compile(r"include\s*\(([^)]*)\)")
QUOTED_RE = re.compile(r'"([^"]+)"')
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.*)$", re.MULTILINE)
BACKTICK_RE = re.compile(r"`([^`\n]+)`")
PATH_RE = re.compile(r"^[\w.\-/]+\.(kt|kts|toml|xml|json|pro|gradle)$")
PLACEHOLDERS = ("TODO", "TBD", "FIXME", "lorem ipsum", "pendiente de completar", "<inserta")


def modules(repo: pathlib.Path) -> list[str]:
    for name in ("settings.gradle.kts", "settings.gradle"):
        p = repo / name
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        out: list[str] = []
        for block in INCLUDE_RE.findall(text):
            out += [q.strip() for q in QUOTED_RE.findall(block) if q.strip().startswith(":")]
        return sorted(set(out))
    return []


def check_doc(repo: pathlib.Path, doc_rel: str, rules: dict, mods: list[str]) -> list[str]:
    errs: list[str] = []
    doc = repo / doc_rel
    if not doc.exists():
        return [f"{doc_rel}: missing"]
    text = doc.read_text(encoding="utf-8", errors="ignore")
    if len(text) < int(rules.get("min_chars", 0)):
        errs.append(f"{doc_rel}: {len(text)} chars < required {rules['min_chars']}")

    headings = " \n ".join(h.strip() for h in HEADING_RE.findall(text)).lower()
    for needle in rules.get("sections", []):
        if needle.lower() not in headings:
            errs.append(f"{doc_rel}: missing section heading containing {needle!r}")

    for token in rules.get("must_contain", []):
        if token not in text:
            errs.append(f"{doc_rel}: missing required reference {token!r}")

    if rules.get("require_all_modules"):
        for m in mods:
            if m not in text:
                errs.append(f"{doc_rel}: gradle module {m} is not documented")

    refs: set[str] = set()
    for raw in BACKTICK_RE.findall(text):
        cand = raw.strip().lstrip("./")
        if "..." in cand or "*" in cand or " " in cand:
            continue
        if not PATH_RE.match(cand):
            continue
        refs.add(cand)
    missing = sorted(r for r in refs if not (repo / r).exists())
    for m in missing:
        errs.append(f"{doc_rel}: cited path does not exist: {m}")
    need = int(rules.get("min_existing_paths", 0))
    if len([r for r in refs if (repo / r).exists()]) < need:
        errs.append(f"{doc_rel}: only {len([r for r in refs if (repo / r).exists()])} "
                    f"valid file references, need {need}")

    low = text.lower()
    for ph in PLACEHOLDERS:
        if ph.lower() in low:
            errs.append(f"{doc_rel}: placeholder text found: {ph!r}")
    return errs


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    repo = pathlib.Path(argv[1]).resolve()
    contract = json.loads(pathlib.Path(argv[2]).read_text(encoding="utf-8"))
    mods = modules(repo)
    errs: list[str] = []
    if not mods:
        errs.append("settings.gradle.kts: no modules found")
    for doc_rel, rules in contract["docs"].items():
        errs += check_doc(repo, doc_rel, rules, mods)
    for e in errs:
        print(f"VIOLATION {e}")
    print(f"checked {len(contract['docs'])} doc(s) against {len(mods)} gradle modules -> "
          f"{'OK' if not errs else f'{len(errs)} violation(s)'}")
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
