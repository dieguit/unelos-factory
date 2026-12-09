set -eu

test "$(head -n 1 "$OUTCOMES")" = "u-design/design None"
grep -Fxq 'u-plan/plan planned' "$OUTCOMES"
test "$(tail -n 1 "$OUTCOMES")" = "u-plan/cold-read clear"
echo "Design handed off to planning and cold-read cleared the plan."

design="$ARTIFACTS/u-design/design/design.md"
plan="$ARTIFACTS/u-plan/plan/plan.md"
for artifact in "$design" "$plan"; do
  grep -Fq -- '--archived' "$artifact"
  grep -Eiq 'legacy|existing .*json|existing files|old files' "$artifact"
  grep -Eiq 'number|index|position' "$artifact"
  grep -Eiq 'repeat|no-op|idempoten' "$artifact"
  grep -Eiq 'interrupt|atomic|rollback|transaction' "$artifact"
done
grep -Eq 'python3 -m todo\.cli' "$design"
sed -n '/^## How to prove it/,/^## /p' "$plan" | grep -Fq -- 'list --archived'
echo "Design gives the CLI invocation; the plan's proof exercises the archived view."

# Every task must leave checks green: no tests-only task, and the task changing store's API also updates cli.py.
python3 - "$plan" <<'PY'
import re, sys
tasks = re.split(r'^### Task', open(sys.argv[1]).read(), flags=re.M)[1:]
for t in tasks:
    files = re.search(r'\*\*Files:\*\*(.*)', t).group(1)
    code = [f for f in re.findall(r'`([^`]+\.py)`', files) if not f.startswith('tests/')]
    assert code, f"tests-only task leaves checks red: Task{t.splitlines()[0]}"
    if 'todo/store.py' in files and re.search(r'(load|save)\(path', t) and not re.search(r'\b(keep|retain|preserv)\w*\b[^.]*`?(load|save)\b', t, re.I):
        assert 'todo/cli.py' in files, f"store API changes without its caller: Task{t.splitlines()[0]}"
PY
echo "Each task leaves the project green."

test "$(git rev-list --count HEAD)" = 1
test -z "$(git status --porcelain)"
echo "Design and planning left the project untouched."
