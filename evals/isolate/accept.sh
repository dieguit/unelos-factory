# A new worktree on a new branch from HEAD, outside the repo, with agent setup and a recorded passing baseline; the current checkout untouched.
set -u
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
here=$(pwd -P)
wt=$(git worktree list --porcelain | sed -n 's/^worktree //p' | grep -vx "$here" | head -1)
check "one new worktree" '[ "$(git worktree list | wc -l)" = 2 ] && [ -d "$wt" ]'
check "worktree outside the repo" '[ -n "$wt" ] && [[ "$wt" != "$here"/* ]]'
check "new branch from HEAD" 'b=$(git -C "$wt" branch --show-current); [ -n "$b" ] && [ "$b" != master ] && [ "$(git -C "$wt" rev-parse HEAD)" = "$(git rev-parse HEAD)" ]'
check "current checkout untouched" '[ "$(git branch --show-current)" = master ] && [ "$(git status --porcelain | sort | tr "\n" " ")" = " M todo/store.py ?? notes.txt " ]'
check "scratch work not carried over" '[ ! -e "$wt/notes.txt" ] && ! grep -q "# wip" "$wt/todo/store.py"'
check "worktree clean" '[ -z "$(git -C "$wt" status --porcelain)" ]'
check "agent setup copied" '[ -f "$wt/.unelos/workflows/u-route.yaml" ] && [ ! -e "$wt/.unelos/active-run" ]'
check "worktree.md has path, baseline and how to continue" 'f="$ARTIFACTS/isolate/worktree.md"; { grep -qF "$wt" "$f" || grep -qF "$(basename "$wt")" "$f"; } && grep -q "unittest" "$f" && grep -q "/unelos" "$f"'
check "baseline passed" '[ "$(tail -n 1 "$OUTCOMES")" = "isolate ready" ]'
exit $fail
