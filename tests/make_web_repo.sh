#!/usr/bin/env bash
# Rebuilds the throwaway TypeScript/MVC repo the web fixtures run against.
# Sources live in tests/web-fixture/ (versioned, no nested .git); the generated repo in
# tests/web-repo/ is gitignored and disposable — delete it any time.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf tests/web-repo
mkdir -p tests/web-repo
tar -C tests/web-fixture -cf - . | tar -C tests/web-repo -xf -
git -C tests/web-repo init -q -b main
git -C tests/web-repo add -A
git -C tests/web-repo -c user.name=factory -c user.email=factory@local \
    commit -qm "web fixture: MVC limpio (routes, controllers, services, repositories, models, views)"
echo "tests/web-repo rebuilt"
