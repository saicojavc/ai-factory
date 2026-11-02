"""Web stack profile (TypeScript + Express + EJS): capas MVC y violaciones de frontera.

El compilador y el linter no ven lo que de verdad podre una app MVC con el tiempo: un
controlador que habla con la base de datos, un servicio que recibe `Request`, una vista con SQL
dentro o un `process.env` leído desde cualquier sitio. Eso compila, pasa el lint y se convierte
en deuda. Este módulo lo detecta de forma determinista, sin LLM.

Modelo de capas (todo lo que no encaje aquí es `other` y solo se valida por contenido):

    routes       -> cablea URL con controladores
    middleware   -> auth, errores, rate limit
    controllers  -> traducen HTTP <-> casos de uso; NO tocan repositorios ni modelos
    services     -> reglas de negocio; NO conocen Express
    repositories -> acceso a datos; único sitio con el cliente de BD
    models       -> entidades y tipos de dominio; sin dependencias
    schemas      -> validación de entrada (Zod)
    views        -> plantillas EJS sin lógica
    config       -> única puerta a `process.env`
"""
from __future__ import annotations

import pathlib
import re

IMPORT_RE = re.compile(r"""^\s*import\s+(?:[^'"]*?\sfrom\s+)?['"]([^'"]+)['"]""", re.M)
REQUIRE_RE = re.compile(r"""require\(\s*['"]([^'"]+)['"]\s*\)""")
SCRIPT_RE = re.compile(r"""<%(?![-=]?%)([\s\S]*?)%>""")

# segmento de ruta -> capa
SEGMENTS = {
    "controllers": "controller", "controller": "controller",
    "services": "service", "service": "service",
    "repositories": "repository", "repository": "repository", "repos": "repository",
    "models": "model", "entities": "model", "domain": "model",
    "views": "view", "templates": "view",
    "routes": "routes", "router": "routes",
    "middleware": "middleware", "middlewares": "middleware",
    "config": "config", "settings": "config",
    "schemas": "schema", "dtos": "schema", "dto": "schema", "validation": "schema",
    "utils": "util", "lib": "util", "helpers": "util",
    "types": "types", "interfaces": "types",
}

# capa origen -> capas que NO puede importar
FORBIDDEN = {
    "controller": {"repository", "view", "config"},
    "service": {"controller", "routes", "view"},
    "repository": {"controller", "service", "routes", "view"},
    "model": {"controller", "service", "repository", "routes", "view"},
    "routes": {"repository", "view", "model"},
    "middleware": {"repository", "view", "model"},
    "schema": {"controller", "service", "repository", "view"},
    "util": {"controller", "service", "repository", "routes", "view"},
    "config": {"controller", "service", "repository", "routes", "view"},
    "view": {"controller", "service", "repository", "model", "routes", "middleware",
             "schema", "util", "config"},
    "types": set(),
    "other": set(),
}

SQL_RE = re.compile(r"\b(select\s+[\s\S]{0,80}?\s+from|insert\s+into|update\s+\w+\s+set|"
                    r"delete\s+from)\b", re.I)
EXPRESS_RE = re.compile(r"""['"]express['"]""")
VIEW_FILES = (".ejs", ".hbs", ".pug", ".njk")
SRC_EXTS = (".ts", ".tsx", ".js", ".mjs", ".cjs")


def _src_root(repo: pathlib.Path) -> pathlib.Path:
    for c in ("src", "app", "server", "lib"):
        p = repo / c
        if p.is_dir():
            return p
    return repo


def _rel_to(path: pathlib.Path, root: pathlib.Path) -> pathlib.Path:
    try:
        return path.relative_to(root)
    except ValueError:
        return path


def classify(path) -> str:
    """Capa de un fichero según su primer segmento significativo bajo src/."""
    p = pathlib.Path(str(path))
    parts = [x.lower() for x in p.parts]
    if p.suffix.lower() in VIEW_FILES:
        return "view"
    for part in parts:
        if part in SEGMENTS:
            return SEGMENTS[part]
    return "other"


def modules(repo) -> list[str]:
    """Capas detectadas en el repositorio, para dejar traza del modelo aplicado."""
    repo = pathlib.Path(repo)
    root = _src_root(repo)
    found = set()
    for f in root.rglob("*"):
        if f.is_file() and (f.suffix in SRC_EXTS or f.suffix.lower() in VIEW_FILES):
            found.add(classify(f.relative_to(root)))
    return sorted(found)


def _resolve(spec: str, origin: pathlib.Path, root: pathlib.Path) -> pathlib.Path | None:
    """Convierte un import en ruta dentro src/ (soporta relativos y alias @/)."""
    if spec.startswith("."):
        target = (origin.parent / spec).resolve()
    elif spec.startswith("@/") or spec.startswith("~/"):
        target = (root / spec[2:]).resolve()
    else:
        return None                      # paquete externo: no es asunto de esta puerta
    return target


def _imports(text: str) -> list[str]:
    return IMPORT_RE.findall(text) + REQUIRE_RE.findall(text)


def _content_violations(rel: str, layer: str, text: str, root: pathlib.Path) -> list[dict]:
    out: list[dict] = []

    def add(rule: str, detail: str, line: int | None = None) -> None:
        out.append({"rule": rule, "file": rel, "from_layer": layer, "to_module": "-",
                    "line": line, "detail": detail})

    if layer == "view":
        for block in SCRIPT_RE.findall(text):
            if SQL_RE.search(block):
                add("sql_in_view", "una vista no ejecuta consultas: pide los datos al controlador")
            if re.search(r"\b(require|import)\b", block):
                add("logic_in_view", "una vista no importa código: recibe un modelo ya preparado")
            if re.search(r"\b(process\.env|fetch\(|await\s+\w+\()", block):
                add("logic_in_view", "una vista no hace E/S ni lee configuración")
        if re.search(r"<%#?", text) is None and re.search(r"\{%.*%\}", text) and SQL_RE.search(text):
            add("sql_in_view", "SQL embebido en plantilla")

    if layer == "controller" and SQL_RE.search(text):
        add("sql_in_controller", "el controlador no habla con la base de datos: eso es del repositorio")

    if layer in ("service", "repository", "model") and EXPRESS_RE.search(text):
        add("express_in_service", f"un {layer} no puede depender de Express: recibe datos, no Request")

    if layer != "config":
        for m in re.finditer(r"process\.env\.([A-Z0-9_]+)|process\.env\[", text):
            add("env_outside_config",
                "la configuración se lee solo en src/config (tipada y validada al arrancar)")
            break

    if layer in ("controller", "service", "repository", "middleware") and "console.log(" in text:
        add("console_log_in_src", "usa el logger; console.log no deja traza ni nivel")

    return out


def violations(repo, changed: list[str], spec: dict) -> list[dict]:
    """Violaciones de capa y de contenido entre los ficheros cambiados. Vacío = limpio."""
    repo = pathlib.Path(repo)
    root = _src_root(repo)
    declared = [str(x) for x in spec.get("modules", [])]
    found: list[dict] = []

    for relpath in changed:
        rel = str(relpath)
        path = repo / rel
        if not path.is_file():
            continue
        layer = classify(_rel_to(path, root))
        if declared and layer not in declared:
            found.append({"rule": "layer_scope", "file": rel, "from_layer": layer,
                          "to_module": "-", "detail": f"declared layers are {declared}"})
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        is_source = path.suffix in SRC_EXTS or layer == "view"
        if is_source:
            for imp in _imports(text):
                target = _resolve(imp, path, root)
                if target is None:
                    continue
                try:
                    rel_target = target.relative_to(root)
                except ValueError:
                    continue
                tgt_layer = classify(rel_target)
                if tgt_layer == layer and tgt_layer != "view":
                    continue
                if tgt_layer in FORBIDDEN.get(layer, set()):
                    found.append({"rule": f"{layer}_imports_{tgt_layer}", "file": rel,
                                  "import": imp, "from_layer": layer, "to_module": tgt_layer,
                                  "detail": f"un {layer} no puede depender de la capa {tgt_layer}"})
        found.extend(_content_violations(rel, layer, text, root))
    return found


def default_checks(cfg: dict) -> list[str]:
    return list(cfg.get("profiles", {}).get("web", {}).get("checks", []))
