#!/usr/bin/env bash
# Copia de seguridad local del vault con git. Silencioso si todo va bien
# (stdout vacío = no se envía nada); si falla, sale con código != 0 y Hermes avisa.
set -euo pipefail
ASIST_HOME="${ASIST_HOME:-$HOME/asistente}"
VAULT="$(cat "$ASIST_HOME/config/vault_path.txt" 2>/dev/null || echo "$HOME/Obsidian/SegundoCerebro")"
VAULT="${VAULT/#\~/$HOME}"
cd "$VAULT"
[ -d .git ] || git init -q
git add -A
if ! git diff --cached --quiet; then
  git -c user.name="asistente" -c user.email="asistente@localhost" commit -q -m "backup $(date -Is)"
fi

# latido
python3 "$HOME/.hermes/scripts/hb.py" asist_backup >/dev/null 2>&1 || true
