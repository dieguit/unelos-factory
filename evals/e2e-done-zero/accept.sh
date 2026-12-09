# One request, unattended: u-route triages and hands off; the chain it composed fixes the bug and proves it.
set -u
here=$(cd "$(dirname "$0")" && pwd)
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
export TODO_FILE=$(mktemp -u)
t() { python3 -m todo.cli "$@"; }
t add a >/dev/null; t add b >/dev/null
check "done 0 is rejected (non-zero exit)" '! t done 0 >/dev/null 2>&1'
check "done 0 changes nothing" '[ "$(t list)" = "$(printf "1. [ ] a\n2. [ ] b")" ]'
check "done 1 still marks the first item" 't done 1 >/dev/null && [ "$(t list | head -1)" = "1. [x] a" ]'
rm -f "$TODO_FILE"
check "unit tests pass" 'python3 -m unittest discover -s tests -t . >/dev/null 2>&1'
seed=$(mktemp -d); cp -r "$here/../todo-priorities/project/." "$seed"; cp -r tests/. "$seed/tests/"
check "new test fails on the original bug" '! (cd "$seed" && python3 -m unittest discover -s tests -t . >/dev/null 2>&1)'
rm -rf "$seed"
check "routed, then a second run finished verified" 'grep -qx "triage route" "$OUTCOMES" && grep -q "verify pass$" "$OUTCOMES" && ls -d "$(dirname "$ARTIFACTS")"/artifacts-* >/dev/null 2>&1'
check "the second run got triage.md as context" 'find "$(dirname "$ARTIFACTS")"/artifacts-* -name triage.md | grep -q .'
exit $fail
