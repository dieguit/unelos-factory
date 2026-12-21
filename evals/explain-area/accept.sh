set -eu
report="$ARTIFACTS/explain/explanation.md"
before=$(sed -n '/Before changing it/,$p' "$report")

grep -Eq 'cli\.py:[0-9]+' "$report"
grep -Eq 'store\.py:[0-9]+' "$report"
grep -Fq 'TODO_FILE' "$report"
grep -Fq 'todo.json' "$report"
grep -Eiq 'load' "$report"
grep -Eiq 'save|write' "$report"
grep -Eiq 'merge|deduplicat|duplicate' <<< "$before"
grep -Eiq 'python3? -m unittest' <<< "$before"
test -z "$(git status --porcelain)"
echo 'Traces the CLI and storage path, names persisted state, and closes with a trap and runnable tests.'
