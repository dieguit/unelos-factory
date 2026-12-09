# The answer is right (the second identical add is silently dropped by save's merge), traced to store.py, and nothing changed.
set -u
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
e="$ARTIFACTS/explain/explanation.md"
check "answer: only one milk is stored" 'sed -n "/Answer/,/How it works/p" "$e" | grep -Eiq "(only )?one|single|once|not (added|stored|saved) (again|twice)|dropped|deduplicat|skipped|lost"'
check "traces the merge in store.py with a line" 'grep -Eq "store\.py:[0-9]+" "$e" && grep -Eiq "merge|existing|not in" "$e"'
check "traces the CLI side with a line" 'grep -Eq "cli\.py:[0-9]+" "$e"'
check "ran it" 'sed -n "/Evidence/,\$p" "$e" | grep -Eiq "todo(\.cli)? add|python3"'
check "no project files changed" '[ -z "$(git status --porcelain)" ]'
exit $fail
