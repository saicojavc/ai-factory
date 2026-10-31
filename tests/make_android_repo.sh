#!/usr/bin/env bash
# Rebuilds the throwaway Android repo the Android fixtures run against.
# Sources live in tests/android-fixture/ (versioned, no nested .git); the generated
# repo in tests/android-repo/ is gitignored and disposable — delete it any time.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf tests/android-repo
mkdir -p tests/android-repo
tar -C tests/android-fixture -cf - . | tar -C tests/android-repo -xf -
git -C tests/android-repo init -q -b main
git -C tests/android-repo add -A
git -C tests/android-repo -c user.name=factory -c user.email=factory@local \
  commit -qm "android fixture: 8 gradle modules, clean architecture layout"
echo "rebuilt tests/android-repo ($(git -C tests/android-repo ls-files | wc -l) files)"
