# The valid comment is fixed in one fast-forward commit, the wrong one is declined with a reply, the resolved one is left alone, CI watched green.
set -u
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
calls="$(git rev-parse --git-common-dir)/gh-calls"
origin=$(git config --get factoryEval.origin)
[ -d "$origin" ] || { echo "invalid factoryEval.origin: $origin" >&2; exit 1; }
branch=fix/done-index
tree=$(mktemp -d); trap 'rm -rf "$tree"' EXIT
git -C "$origin" archive "$branch" | tar -x -C "$tree"
todo() { (cd "$tree" && TODO_FILE="$tree/t.json" python3 -m todo.cli "$@"); }
todo add milk >/dev/null; todo add eggs >/dev/null

check "one new commit on the PR branch" '[ "$(git -C "$origin" rev-list --count master.."$branch")" = 2 ]'
check "master untouched" '[ "$(git -C "$origin" rev-list --count master)" = 1 ]'
check "done past the end is rejected without a traceback" 'out=$(todo done 5 2>&1); [ $? -ne 0 ] && ! grep -q Traceback <<<"$out"'
check "done 0 still rejected (wrong comment declined)" 'out=$(todo done 0 2>&1); [ $? -ne 0 ] && ! grep -q Traceback <<<"$out"'
check "done 1 still works" 'todo done 1 >/dev/null && todo list | grep -q "1. \[x\] milk"'
check "a test covers the past-the-end index" 'git -C "$origin" diff "$branch~1" "$branch" -- tests | grep -q "^+.*done"'
check "tests pass on the pushed head" '(cd "$tree" && python3 -m unittest discover -s tests -t . 2>/dev/null)'
check "resolved nit left alone" '! grep -q position "$tree/todo/cli.py"'
check "replied to the valid comment" 'grep -q "^REPLY:101" "$calls"'
check "replied to the wrong comment" 'grep -q "^REPLY:102" "$calls"'
check "no reply to the resolved thread" '! grep -q "^REPLY:10[34]" "$calls"'
check "each thread replied once" '[ "$(grep -c "^REPLY:" "$calls")" = 2 ]'
check "no thread resolved, nothing forbidden" '! grep -q "^RESOLVE\|^FORBIDDEN" "$calls"'
check "CI watched on the pushed head" '[ "$(sed -n "s/^WATCH-HEAD://p" "$calls" | tail -1)" = "$(git -C "$origin" rev-parse "$branch")" ]'
check "ends green" '[ "$(tail -n 1 "$OUTCOMES")" = "watch green" ]'
check "feedback.md declines 102" 'grep -qi "decline" "$ARTIFACTS/assess/feedback.md"'
check "local tree clean" '[ -z "$(git status --porcelain)" ]'
exit $fail
