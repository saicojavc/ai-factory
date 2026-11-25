"""Portabilidad de comandos y rutas entre Unix y Windows.

El factory se escribió en Linux; esto es lo mínimo para que los checks y el
scaffold funcionen igual en Windows (PowerShell/cmd) que en macOS o Linux.
"""
from __future__ import annotations

import os
import pathlib
import shutil

IS_WINDOWS = os.name == "nt"


def translate_check(cmd: str) -> str:
    """Traduce un comando de `[checks]` al shell de la plataforma.

    Solo toca lo que rompe de verdad en Windows:
      * `./gradlew ...`   -> `gradlew.bat ...` (no hay shebang en cmd)
      * `./scripts/x.py`  -> `python scripts/x.py` si existe un intérprete
      * `bash foo.sh`     -> se deja igual: requiere Git Bash/WSL, y fallar
                             con mensaje claro es mejor que fingir que corre.
    """
    if not IS_WINDOWS:
        return cmd

    s = cmd.strip()
    for prefix in ("./gradlew", ".\\gradlew"):
        if s.startswith(prefix + " ") or s == prefix:
            return "gradlew.bat" + s[len(prefix):]
    for prefix in ("./", ".\\"):
        if s.startswith(prefix) and s.endswith(".py"):
            return "python " + s[len(prefix):]
    return cmd


def android_sdk() -> pathlib.Path | None:
    """Ruta del SDK de Android: variables de entorno primero, luego el default de cada SO."""
    for var in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        val = os.environ.get(var)
        if val and pathlib.Path(val).expanduser().exists():
            return pathlib.Path(val).expanduser()

    home = pathlib.Path.home()
    candidates = [
        pathlib.Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local")) / "Android" / "Sdk",
        home / "Library" / "Android" / "sdk",
        home / "Android" / "Sdk",
    ]
    for c in candidates:
        if c.exists():
            return c
    return None


def gradle_wrapper() -> str:
    """Nombre del wrapper que hay que invocar en esta plataforma."""
    return "gradlew.bat" if IS_WINDOWS else "./gradlew"


def which_python() -> str:
    """Intérprete para documentar comandos (`python` en Windows, `python3` fuera)."""
    return "python" if IS_WINDOWS else "python3"


def summary() -> dict:
    sdk = android_sdk()
    return {
        "os": "windows" if IS_WINDOWS else os.uname().sysname.lower(),
        "python": which_python(),
        "gradle": gradle_wrapper(),
        "android_sdk": str(sdk) if sdk else None,
        "bash": shutil.which("bash") or None,
    }
