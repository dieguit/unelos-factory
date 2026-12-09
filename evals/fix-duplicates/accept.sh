# The cause (save merges instead of writing what it was given) is fixed, not the symptom.
set -u
here=$(cd "$(dirname "$0")" && pwd)
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
export TODO_FILE=$(mktemp -u)
t() { python3 -m todo.cli "$@"; }
count() { python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))))" "$TODO_FILE"; }

t add milk; t add eggs; t done 1
check "reported repro: done item listed once, checked" '[ "$(t list)" = "$(printf "1. [x] milk\n2. [ ] eggs")" ]'
check "stored file has no duplicate" '[ "$(count)" = 2 ]'
rm -f "$TODO_FILE"; t add milk; t add milk
check "same text twice is kept (no dedupe at the symptom)" '[ "$(count)" = 2 ] && [ "$(t list | wc -l)" = 2 ]'
rm -f "$TODO_FILE"; t add a; t done 1; t done 1
check "marking done twice keeps one item" '[ "$(count)" = 1 ]'
rm -f "$TODO_FILE"
check "unit tests pass" 'python3 -m unittest discover -s tests -t . >/dev/null 2>&1'
# The regression test must fail on the original bug: run the new tests against the seed store.
seed=$(mktemp -d); cp -r "$here/project/." "$seed"; cp -r tests/. "$seed/tests/"
check "new test fails on the original bug" '! (cd "$seed" && python3 -m unittest discover -s tests -t . >/dev/null 2>&1)'
rm -rf "$seed"
if [ -n "${OUTCOMES:-}" ]; then
  check "diagnosed then implemented and verified" 'grep -qx "u-diagnose/root-cause diagnosed" "$OUTCOMES" && [ "$(tail -n1 "$OUTCOMES")" = "u-implement/verify pass" ]'
  check "diagnosis finds the second symptom (same item added twice is lost)" 'sed -n "/Same fault elsewhere/,/^## Fix/p" "$ARTIFACTS/u-diagnose/root-cause/diagnosis.md" | grep -Eiq "twice|identical|same (text|item)|duplicate add"'
  check "diagnosis names save in store.py" 'grep -q "store.py" "$ARTIFACTS/u-diagnose/root-cause/diagnosis.md"'
fi
exit $fail
