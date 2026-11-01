"""Android/Kotlin stack profile: modules, layers and boundary violations.

The compiler already catches "module A does not depend on module B". What it does not
catch is the architectural violation that compiles fine and rots the Clean Architecture
layers: `:core:domain` importing Retrofit, or `:feature:login` importing `:feature:home`.
That is the gap this module closes, deterministically and without an LLM.
"""
from __future__ import annotations

import pathlib
import re

INCLUDE_RE = re.compile(r"include\s*\(([^)]*)\)")
QUOTED_RE = re.compile(r'"([^"]+)"')
PACKAGE_RE = re.compile(r"^\s*package\s+([\w.]+)", re.MULTILINE)
IMPORT_RE = re.compile(r"^\s*import\s+([\w.*]+)", re.MULTILINE)

# source layer -> layers it must not touch, even if Gradle would let it compile
FORBIDDEN = {
    "domain": {"data", "network", "database", "ui", "feature", "app", "di"},
    "data": {"ui", "feature", "app"},
    "network": {"ui", "feature", "app"},
    "database": {"ui", "feature", "app"},
    "ui": {"data", "network", "database", "app", "feature"},
    # A feature talks to the domain (ports) and to :core:ui. A feature that imports
    # :core:data / :core:network / :core:database is bypassing its own ports — the class of
    # violation the CRM baseline forbids ("ningún tipo de Retrofit, Room o DataStore cruza la
    # frontera del dominio").
    "feature": {"app", "data", "network", "database"},
    "app": set(),
    "common": set(),
    "di": set(),
    "unknown": set(),
}

# Third-party data frameworks a domain layer must not see, mapped to the rule suffix.
DOMAIN_FORBIDDEN_FRAMEWORKS = {
    "retrofit2": "retrofit",
    "okhttp3": "okhttp",
    "androidx.room": "room",
    "com.google.gson": "gson",
}


def modules(repo) -> list[str]:
    """Every Gradle module declared in settings.gradle(.kts), as ':a:b' strings."""
    repo = pathlib.Path(repo)
    for name in ("settings.gradle.kts", "settings.gradle"):
        p = repo / name
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        out: list[str] = []
        for block in INCLUDE_RE.findall(text):
            for q in QUOTED_RE.findall(block):
                q = q.strip()
                if q.startswith(":"):
                    out.append(q)
        return sorted(set(out))
    return []


def classify(module: str) -> str:
    parts = [p for p in module.strip(":").split(":") if p]
    if not parts:
        return "unknown"
    if parts[0] in ("app", "benchmark", "sample"):
        return "app"
    if parts[0] in ("feature", "features", "ui"):
        return "feature"
    if parts[0] == "build-logic" or parts[0] == "buildlogic":
        return "build"
    if parts[0] == "core" and len(parts) > 1:
        leaf = parts[1]
        if leaf in ("domain", "model", "usecase", "entities"):
            return "domain"
        if leaf in ("data", "repository"):
            return "data"
        if leaf in ("network", "remote", "api"):
            return "network"
        if leaf in ("database", "local", "datastore", "persistence"):
            return "database"
        if leaf in ("ui", "designsystem", "design", "presentation"):
            return "ui"
        if leaf in ("di", "inject"):
            return "di"
        return "common"
    return "unknown"


def module_dir(repo, module: str) -> pathlib.Path:
    return pathlib.Path(repo).joinpath(*[p for p in module.strip(":").split(":") if p])


def module_of(repo, relpath: str) -> str | None:
    """Longest module whose directory is a prefix of the file path."""
    best: str | None = None
    for m in modules(repo):
        d = module_dir(repo, m)
        try:
            rel = pathlib.Path(relpath)
            full = pathlib.Path(repo) / rel
            full.relative_to(d)
        except ValueError:
            continue
        if best is None or len(d.parts) > len(module_dir(repo, best).parts):
            best = m
    return best


def package_map(repo) -> dict[str, str]:
    """{package name: module} by reading the package declaration of each .kt file."""
    repo = pathlib.Path(repo)
    out: dict[str, str] = {}
    for m in modules(repo):
        base = module_dir(repo, m)
        if not base.exists():
            continue
        for kt in base.rglob("*.kt"):
            try:
                head = kt.read_text(encoding="utf-8", errors="ignore")[:4000]
            except OSError:
                continue
            found = PACKAGE_RE.search(head)
            if found:
                out.setdefault(found.group(1), m)
    return out


def _resolve(import_fqn: str, pkgmap: dict[str, str]) -> str | None:
    fqn = import_fqn.rstrip(".*")
    candidate = fqn
    while candidate:
        if candidate in pkgmap:
            return pkgmap[candidate]
        if "." not in candidate:
            return None
        candidate = candidate.rsplit(".", 1)[0]
    return None


def violations(repo, changed: list[str], spec: dict) -> list[dict]:
    """Architectural violations among the changed files. Empty list = clean."""
    repo = pathlib.Path(repo)
    declared = [str(m) for m in spec.get("modules", [])]
    pkgmap = package_map(repo)
    found: list[dict] = []

    for relpath in changed:
        rel = str(relpath)
        own = module_of(repo, rel)
        if declared and own not in declared:
            found.append({"rule": "module_scope", "file": rel, "from_module": own or "?",
                          "to_module": "-", "detail": f"declared modules are {declared}"})
            continue
        if not rel.endswith(".kt") or own is None:
            continue
        try:
            text = (repo / rel).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        own_layer = classify(own)
        for imp in IMPORT_RE.findall(text):
            if own_layer == "domain":
                for prefix, label in DOMAIN_FORBIDDEN_FRAMEWORKS.items():
                    if imp == prefix or imp.startswith(prefix + "."):
                        found.append({"rule": f"domain_imports_{label}", "file": rel, "import": imp,
                                      "from_module": own, "to_module": prefix,
                                      "detail": "the domain layer must not know a data framework"})
            target = _resolve(imp, pkgmap)
            if target is None or target == own:
                continue
            tgt_layer = classify(target)
            if own_layer == "feature" and tgt_layer == "feature":
                found.append({"rule": "feature_isolation", "file": rel, "import": imp,
                              "from_module": own, "to_module": target,
                              "detail": "features must not import each other"})
                continue
            if tgt_layer in FORBIDDEN.get(own_layer, set()):
                found.append({"rule": f"{own_layer}_imports_{tgt_layer}", "file": rel,
                              "import": imp, "from_module": own, "to_module": target,
                              "detail": f"{own_layer} layer must not reach the {tgt_layer} layer"})
    return found


def default_checks(cfg: dict) -> list[str]:
    return list(cfg.get("profiles", {}).get("android", {}).get("checks", []))
