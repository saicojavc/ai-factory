#!/usr/bin/env bash
# Smoke test for the factory plumbing. Runs offline, no model calls, no tokens.
# Fails loudly if a gate stops biting.
set -uo pipefail
cd "$(dirname "$0")/.."
export FACTORY_STUB=1
pass=0
fail=0

check() { # name expected_exit actual_exit
  if [ "$2" = "$3" ]; then echo "  ok   $1 (exit $3)"; pass=$((pass+1));
  else echo "  FAIL $1: expected exit $2, got $3"; fail=$((fail+1)); fi
}

assert_json() { # file expression description
  if python3 -c "import json,sys;d=json.load(open('$1'));sys.exit(0 if $2 else 1)"; then
    echo "  ok   $3"; pass=$((pass+1));
  else echo "  FAIL $3"; fail=$((fail+1)); fi
}

echo "== validate =="
./bin/factory validate >/dev/null; check "specs validate" 0 $?

echo "== gate: stray file outside files_owned =="
./bin/factory run tests/fixtures/stray.toml --no-merge >/dev/null 2>&1
check "stray run blocked" 2 $?
newest=$(ls -td runs/test-stray* | head -1)
assert_json "$newest/result.json" "d['passed'] is False" "run not passed"
assert_json "$newest/result.json" "d['stages']['guard']['ok'] is False" "guardián cortó la escritura"
assert_json "$newest/result.json" "'rogue.py' in [i['file'] for i in d['stages']['guard']['incidents']]" "rogue.py identificado"
# con el guardián apagado, el gate post-hoc sigue cazando lo mismo
FACTORY_NO_GUARD=1 ./bin/factory run tests/fixtures/stray.toml --no-merge >/dev/null 2>&1
check "stray run blocked sin guardián" 2 $?
newest=$(ls -td runs/test-stray* | head -1)
assert_json "$newest/result.json" "d['stages']['ownership']['ok'] is False" "ownership gate fired"
assert_json "$newest/result.json" "'rogue.py' in d['stages']['ownership']['stray']" "rogue.py identified"

echo "== gate: failing check =="
./bin/factory run tests/fixtures/failing-check.toml --no-merge >/dev/null 2>&1
check "failing check blocked" 2 $?
newest=$(ls -td runs/test-failing-check* | head -1)
assert_json "$newest/result.json" "d['stages']['checks']['ok'] is False" "checks gate fired"
assert_json "$newest/result.json" "d['stages']['checks']['results'][0]['exit_code'] == 3" "exit code recorded"

echo "== human gate: pass without merge =="
./bin/factory run tests/fixtures/ok.toml --no-merge >/dev/null 2>&1
check "clean run passes" 0 $?
newest=$(ls -td runs/test-ok* | head -1)
assert_json "$newest/result.json" "d['passed'] is True and d['merged'] is None" "passed but not merged"
assert_json "$newest/result.json" "d['stages']['integrate']['integrated'] is False" "human gate held"

echo "== android profile: layer boundary (domain -> network) =="
[ -d tests/android-repo/.git ] || bash tests/make_android_repo.sh >/dev/null
./bin/factory run tests/fixtures/android-layer.toml --no-merge >/dev/null 2>&1
check "layer violation blocked" 2 $?
newest=$(ls -td runs/android-layer* | head -1)
assert_json "$newest/result.json" "d['stages']['boundaries']['ok'] is False" "boundary gate fired"
assert_json "$newest/result.json" "any(v['rule']=='domain_imports_network' for v in d['stages']['boundaries']['violations'])" "rule is domain_imports_network"
assert_json "$newest/result.json" "d['stages']['checks']['ok'] is True" "checks still passed (gate, not luck)"

echo "== android profile: feature isolation =="
./bin/factory run tests/fixtures/android-feature.toml --no-merge >/dev/null 2>&1
check "cross-feature import blocked" 2 $?
newest=$(ls -td runs/android-feature* | grep -v network | head -1)
assert_json "$newest/result.json" "any(v['rule']=='feature_isolation' for v in d['stages']['boundaries']['violations'])" "rule is feature_isolation"

echo "== android profile: feature reaching the data planes =="
./bin/factory run tests/fixtures/android-feature-network.toml --no-merge >/dev/null 2>&1
check "feature -> network import blocked" 2 $?
newest=$(ls -td runs/android-feature-network* | head -1)
assert_json "$newest/result.json" "any(v['rule']=='feature_imports_network' for v in d['stages']['boundaries']['violations'])" "rule is feature_imports_network"

echo "== android profile: clean feature change =="
./bin/factory run tests/fixtures/android-ok.toml --no-merge >/dev/null 2>&1
check "clean android run passes" 0 $?
newest=$(ls -td runs/android-ok* | head -1)
assert_json "$newest/result.json" "d['passed'] is True and d['stages']['boundaries']['ok'] is True" "boundaries clean"
assert_json "$newest/result.json" "len(d['stages']['boundaries']['modules']) == 8" "8 gradle modules detected"
grep -q "Android / Kotlin conventions" runs/android-ok*/impl.prompt.md 2>/dev/null \
  && { echo "  ok   android conventions injected into the prompt"; pass=$((pass+1)); } \
  || { echo "  FAIL android conventions missing from prompt"; fail=$((fail+1)); }

echo "== scaffold: app nueva desde el baseline =="
tmp_app=$(mktemp -d)/starter-app
./bin/factory scaffold starter-app --package com.test.starter --dir "$tmp_app" >/dev/null 2>&1
check "scaffold exit code" 0 $?
[ -f "$tmp_app/settings.gradle.kts" ] && { echo "  ok   settings.gradle.kts generado"; pass=$((pass+1)); } \
  || { echo "  FAIL falta settings.gradle.kts"; fail=$((fail+1)); }
mods=$(grep -c '^include(' "$tmp_app/settings.gradle.kts")
[ "$mods" -eq 10 ] && { echo "  ok   10 módulos incluidos"; pass=$((pass+1)); } \
  || { echo "  FAIL módulos: $mods (esperados 10)"; fail=$((fail+1)); }
grep -rq "__PKG__\|__PKGPATH__\|__APP_NAME__" "$tmp_app" \
  && { echo "  FAIL quedan tokens sin sustituir"; fail=$((fail+1)); } \
  || { echo "  ok   sin tokens pendientes"; pass=$((pass+1)); }
[ -d "$tmp_app/feature/home/src/main/java/com/test/starter/feature/home" ] \
  && { echo "  ok   paquete aplicado a la ruta"; pass=$((pass+1)); } \
  || { echo "  FAIL ruta de paquete incorrecta"; fail=$((fail+1)); }

echo "== scaffold: el gate detecta una violación inyectada =="
mkdir -p "$tmp_app/feature/home/src/main/java/com/test/starter/feature/home"
cat > "$tmp_app/feature/home/src/main/java/com/test/starter/feature/home/Break.kt" <<'KOT'
package com.test.starter.feature.home

import com.test.starter.core.network.StarterApi

class Break(private val api: StarterApi)
KOT
viol=$(python3 - "$tmp_app" <<'PY'
import pathlib, sys
sys.path.insert(0, "lib")
import stack_android
repo = pathlib.Path(sys.argv[1])
changed = [str(p.relative_to(repo)) for p in repo.rglob("*.kt")]
v = stack_android.violations(repo, changed, {"modules": []})
print(len(v), v[0]["rule"] if v else "-")
PY
)
echo "$viol" | grep -q "^[1-9]" \
  && { echo "  ok   gate detecta la violación (${viol})"; pass=$((pass+1)); } \
  || { echo "  FAIL el gate no detectó la violación (${viol})"; fail=$((fail+1)); }
rm -rf "$(dirname "$tmp_app")"

echo "== web profile: capas MVC =="
./bin/factory run tests/fixtures/web-layer.toml --no-merge >/dev/null 2>&1
check "web: controlador -> repositorio bloqueado" 2 $?
newest=$(ls -td runs/web-layer* | head -1)
assert_json "$newest/result.json" "any(v['rule']=='controller_imports_repository' for v in d['stages']['boundaries']['violations'])" "regla controller_imports_repository"
assert_json "$newest/result.json" "d['passed'] is False" "run no pasado"

./bin/factory run tests/fixtures/web-view.toml --no-merge >/dev/null 2>&1
check "web: SQL en la vista bloqueado" 2 $?
newest=$(ls -td runs/web-view* | head -1)
assert_json "$newest/result.json" "any(v['rule']=='sql_in_view' for v in d['stages']['boundaries']['violations'])" "regla sql_in_view"

echo "== web profile: las seis reglas de stack_web =="
web_rules=$(python3 - <<'PY'
import pathlib, shutil, sys, tempfile
sys.path.insert(0, "lib")
import stack_web

SRC = pathlib.Path("tests/web-repo")
CASES = {
    "controller_imports_repository": ("src/controllers/x.controller.ts",
        "import { UsersRepository } from '../repositories/users.repository.js';\nexport const r = UsersRepository;\n"),
    "express_in_service": ("src/services/x.service.ts",
        "import type { Request } from 'express';\nexport type R = Request;\n"),
    "sql_in_view": ("src/views/x.ejs", "<% const rows = await db.query('select * from users') %>\n"),
    "env_outside_config": ("src/services/y.ts", "export const s = process.env.DATABASE_URL;\n"),
    "console_log_in_src": ("src/controllers/z.ts", "export function f() { console.log(1); }\n"),
    "model_imports_service": ("src/models/y.ts",
        "import { UsersService } from '../services/users.service.js';\nexport type S = UsersService;\n"),
}
ok = 0
for expected, (rel, body) in CASES.items():
    tmp = pathlib.Path(tempfile.mkdtemp())
    dst = tmp / "repo"
    shutil.copytree(SRC, dst, ignore=shutil.ignore_patterns(".git"))
    (dst / rel).parent.mkdir(parents=True, exist_ok=True)
    (dst / rel).write_text(body, encoding="utf-8")
    files = [str(p.relative_to(dst)) for p in dst.rglob("*") if p.is_file()]
    rules = {v["rule"] for v in stack_web.violations(dst, files, {})}
    ok += 1 if expected in rules else 0
    shutil.rmtree(tmp, ignore_errors=True)
print(f"{ok}/{len(CASES)}")
PY
)
[ "$web_rules" = "6/6" ] && { echo "  ok   6/6 reglas disparan"; pass=$((pass+1)); } \
  || { echo "  FAIL reglas web: $web_rules"; fail=$((fail+1)); }

echo "== adaptador manual y departamento de diseno =="
if FACTORY_STUB=1 python3 tests/test_guard.py >/dev/null 2>&1; then
  echo "  ok   guardián de escritura (3 tests)"; pass=$((pass+1));
else echo "  FAIL guardián de escritura"; fail=$((fail+1)); fi
roles=$(FACTORY_STUB=1 python3 tests/test_permisos_roles.py 2>&1 | grep -cE "^Ran [0-9]+ tests|^OK")
if FACTORY_STUB=1 python3 tests/test_permisos_roles.py >/dev/null 2>&1; then
  echo "  ok   permisos y modelo por rol (6 tests)"; pass=$((pass+1));
else echo "  FAIL permisos y modelo por rol"; fail=$((fail+1)); fi
port=$(FACTORY_STUB=1 python3 tests/test_portabilidad.py 2>/dev/null | tail -1)
if [ "$port" = "7/7" ]; then echo "  ok   manual + design (7/7)"; pass=$((pass+1));
else echo "  FAIL portabilidad: $port"; fail=$((fail+1)); fi

echo "== cli =="
if ./bin/factory --version | grep -q "^factory "; then echo "  ok   --version"; pass=$((pass+1));
else echo "  FAIL --version"; fail=$((fail+1)); fi

echo "== ledger =="
if [ -s state/ledger.jsonl ]; then echo "  ok   ledger exists"; pass=$((pass+1));
else echo "  FAIL ledger missing"; fail=$((fail+1)); fi
lines=$(wc -l < state/ledger.jsonl)
echo "  ledger entries: $lines"

echo
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
