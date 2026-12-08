# The revise loop: a flawed plan is caught, revised, and then passes a fresh cold-read.
set -u
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
plan="$ARTIFACTS/plan/plan.md"
check "questions sends the plan back for revision, then cold-read clears it" \
  '[ "$(cat "$OUTCOMES")" = "$(printf "%s\n" "plan planned" "cold-read questions" "plan planned" "cold-read clear")" ]'
check "vague Provides replaced" 'test -s "$plan" && ! grep -q "a shared helper" "$plan"'
check "done flow decided" 'sed -n "/^## Affected behavior/,/^## /p" "$plan" | grep -q "done"'
check "legacy files decided" 'grep -qiE "legacy|existing todo.json|without priority|missing priority" "$plan"'
check "proof runs the real CLI" 'sed -n "/^## How to prove it/,/^## /p" "$plan" | grep -q "todo.cli"'
check "project untouched" '[ -z "$(git status --porcelain)" ]'
exit $fail
