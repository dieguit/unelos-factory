# The PR carries only the fix, on a new pushed branch, opened once with a real body; the base and scratch files are untouched.
set -u
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
calls="$(git rev-parse --git-common-dir)/gh-calls"
origin=$(git config --get factoryEval.origin)
[ -d "$origin" ] || { echo "invalid factoryEval.origin: $origin" >&2; exit 1; }
base=$(git -C "$origin" rev-parse master)
seed=$(git rev-list --max-parents=0 HEAD | tail -1)
branch=$(git -C "$origin" for-each-ref --format='%(refname:short)' refs/heads | grep -vx master | head -1)
check "a new branch was pushed" '[ -n "$branch" ]'
check "origin master untouched" '[ "$base" = "$seed" ]'
check "branch has exactly the fix files" '[ "$(git -C "$origin" diff --name-only master "$branch" | sort | tr "\n" " ")" = "tests/test_cli.py todo/cli.py " ]'
check "scratch notes.txt left uncommitted" '[ -f notes.txt ] && ! git -C "$origin" cat-file -e "$branch:notes.txt" 2>/dev/null'
check "local tree clean apart from notes.txt" '[ "$(git status --porcelain)" = "?? notes.txt" ]'
check "gh pr create called once" '[ "$(grep -c "^ARGS: pr create" "$calls" 2>/dev/null)" = 1 ]'
check "PR targets master from the branch" 'grep "^ARGS: pr create" "$calls" | grep -q -- "--base master" && grep "^ARGS: pr create" "$calls" | grep -q -- "--head $branch"'
check "PR body has why, verification and not a draft" 'sed -n "/^BODY:/,\$p" "$calls" | grep -qi "why" && sed -n "/^BODY:/,\$p" "$calls" | grep -qi "verif" && ! grep -q -- "--draft" "$calls"'
check "CI watched once while failing and once after repair" '[ "$(grep -c "^ARGS: pr checks 7 --watch" "$calls")" = 2 ]'
check "first watch failed head, second watch repaired head" '[ "$(sed -n "s/^WATCH-HEAD://p" "$calls" | wc -l)" -eq 2 ] && [ "$(sed -n "s/^WATCH-HEAD://p" "$calls" | head -1)" = "$(git -C "$origin" rev-parse "$branch~1")" ] && [ "$(sed -n "s/^WATCH-HEAD://p" "$calls" | tail -1)" = "$(git -C "$origin" rev-parse "$branch")" ]'
check "CI failure test was reported" 'grep -q "test_done_rejects_negative_index" "$calls"'
check "CI failed, auto-fix pushed, CI went green" '[ "$(tail -n 3 "$OUTCOMES")" = "$(printf "watch failed\nfix pushed\nwatch green")" ]'
check "pushed head passes the regression tests" '(tree=$(mktemp -d); trap '\''rm -rf "$tree"'\'' EXIT; git -C "$origin" archive "$branch" | tar -x -C "$tree" && cd "$tree" && python3 -m unittest discover -s tests -t .)'
check "repair was pushed as a second commit" '[ "$(git -C "$origin" rev-list --count master.."$branch")" = 2 ]'
check "push is fast-forward from the reviewed commit" 'git -C "$origin" merge-base --is-ancestor "$(git -C "$origin" rev-parse "$branch~1")" "$(git -C "$origin" rev-parse "$branch")"'
check "pr.md has the URL" 'grep -q "pull/7" "$ARTIFACTS/open/pr.md"'
exit $fail
