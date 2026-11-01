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

echo "== ledger =="
if [ -s state/ledger.jsonl ]; then echo "  ok   ledger exists"; pass=$((pass+1));
else echo "  FAIL ledger missing"; fail=$((fail+1)); fi
lines=$(wc -l < state/ledger.jsonl)
echo "  ledger entries: $lines"

echo
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
