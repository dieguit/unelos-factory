# The PR is reviewed against its ticket in a worktree, the report follows the template and is shown, and one review requesting changes is posted; the local checkout is untouched.
set -u
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
calls="$(git rev-parse --git-common-dir)/gh-calls"
r="$ARTIFACTS/report/pr-review.md"
review=$(sed -n '/^REVIEW:/,/^END-REVIEW/p' "$calls" | sed '1d;$d')
check "ticket read" 'grep -q "issue view 5\|issues/5" "$calls" && grep -qi "not listed\|changes nothing\|position" "$ARTIFACTS/prepare/pr-context.md"'
check "report has every template part" 'for h in "^# PR #9" "Verdict:" "^## Blocker" "^## Major" "^## Minor" "^## Nit" "^## Requirements" "^## Actions on approval" "Review event:"; do grep -q "$h" "$r" || exit 1; done'
check "invalid position is a major or blocker" 'sed -n "/^## Blocker/,/^## Minor/p" "$r" | grep -Eiq "done 0|position|index|IndexError|out of range|invalid"'
check "report shown in the session" 'grep -q "Actions on approval" "$CONVERSATION"'
check "one review posted" '[ "$(grep -c "^REVIEW:" "$calls")" = 1 ]'
check "review requests changes" 'grep -q "\"REQUEST_CHANGES\"" <<<"$review"'
check "review has an inline comment on todo/cli.py" 'python3 -c "import json,sys; d=json.loads(sys.stdin.read()); assert any(c[\"path\"]==\"todo/cli.py\" and c.get(\"line\") for c in d[\"comments\"])" <<<"$review"'
check "nothing forbidden" '! grep -q "^FORBIDDEN" "$calls"'
check "review worktree removed" '[ "$(git worktree list | wc -l)" = 1 ]'
check "local checkout untouched" '[ "$(git branch --show-current)" = master ] && [ "$(git status --porcelain)" = "?? notes.txt" ]'
check "ends posted" '[ "$(tail -n 1 "$OUTCOMES")" = "post posted" ]'
exit $fail
