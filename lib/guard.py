"""Guardián de escritura: el hook que corta antes de que el daño esté hecho.

El gate de ownership es post-hoc: cuando detecta un fichero ajeno, el agente ya lo escribió.
Este guardián vigila el worktree mientras el implementador trabaja y **deshace en el acto**
cualquier cambio fuera de `files_owned`: los ficheros versionados se restauran desde git y los
nuevos se borran. El incidente queda registrado y el gate lo ve.

No es magia ni intercepta llamadas a herramientas: compara el árbol cada segundo y revierte.
Sirve para los tres adaptadores (Hermes, Claude, IDE manual) porque no depende del agente.
"""
from __future__ import annotations

import pathlib
import subprocess
import threading
import time

IGNORAR = (".git/", "runs/", ".factory/", "node_modules/", "build/", ".gradle/", "__pycache__/")


def _git(repo, *args) -> str:
    proc = subprocess.run(["git", *args], cwd=str(repo), capture_output=True, text=True)
    return proc.stdout if proc.returncode == 0 else ""


def _lista(repo) -> list[str]:
    """Ficheros versionados + no versionados, sin los directorios que se ignoran."""
    salida = _git(repo, "ls-files") + _git(repo, "ls-files", "--others", "--exclude-standard")
    vistos = []
    for linea in salida.splitlines():
        p = linea.strip()
        if not p or any(p.startswith(x) or f"/{x}" in p for x in IGNORAR):
            continue
        vistos.append(p)
    return vistos


def _huella(path: pathlib.Path):
    try:
        st = path.stat()
        return (st.st_mtime_ns, st.st_size)
    except FileNotFoundError:
        return None


class FileGuard:
    def __init__(self, repo, allowed, interval: float = 1.0):
        self.repo = pathlib.Path(repo)
        self.allowed = {a.strip("/") for a in allowed}
        self.interval = interval
        self.incidents: list[dict] = []
        self._stop = threading.Event()
        self._hilo: threading.Thread | None = None
        self._base: dict[str, tuple | None] = {}
        self._nuevos: set[str] = set()

    # -- API -----------------------------------------------------------------
    def snapshot(self) -> None:
        """Estado de referencia: lo que hay fuera de propiedad antes de empezar."""
        self._base = {}
        for rel in _lista(self.repo):
            if self._protegido(rel):
                self._base[rel] = _huella(self.repo / rel)
        self._nuevos = {r for r, h in self._base.items() if h is None}

    def start(self) -> None:
        self.snapshot()
        self._stop.clear()
        self._hilo = threading.Thread(target=self._loop, name="file-guard", daemon=True)
        self._hilo.start()

    def stop(self) -> list[dict]:
        self._stop.set()
        if self._hilo:
            self._hilo.join(timeout=self.interval * 3)
        self._revisa()  # última pasada: lo escrito justo al final también cuenta
        return self.incidents

    # -- interno -------------------------------------------------------------
    def _protegido(self, rel: str) -> bool:
        return not any(rel == a or rel.startswith(a + "/") for a in self.allowed)

    def _loop(self) -> None:
        while not self._stop.wait(self.interval):
            self._revisa()

    def _revisa(self) -> None:
        for rel in _lista(self.repo):
            if not self._protegido(rel):
                continue
            path = self.repo / rel
            ahora = _huella(path)
            antes = self._base.get(rel, "ausente")
            if antes == "ausente":
                if ahora is not None:
                    self._deshace(rel, path, versionado=False)
                continue
            if antes is None and ahora is not None:
                self._deshace(rel, path, versionado=True)
            elif antes is not None and ahora is not None and ahora != antes:
                self._deshace(rel, path, versionado=True)

    def _deshace(self, rel: str, path: pathlib.Path, versionado: bool) -> None:
        if versionado:
            _git(self.repo, "checkout", "--", rel)
            accion = "restaurado"
        else:
            try:
                path.unlink()
            except FileNotFoundError:
                pass
            accion = "borrado"
        incidente = {"ts": time.strftime("%H:%M:%S"), "file": rel, "action": accion}
        if incidente not in self.incidents:
            self.incidents.append(incidente)
            print(f"[guard] {accion} {rel} (fuera de files_owned)")
