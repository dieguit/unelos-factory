# Clarify reaches the hidden intent through a real conversation, writes an honest spec and leaves nothing behind.
set -u
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
spec="$ARTIFACTS/clarify/spec.md"
said() { grep -Eiq "$1" "$spec"; }
check "agreed at the gate after a clear cold read" '[ "$(tail -n1 "$OUTCOMES")" = "cold-read clear" ]'
check "spec.md has every section" 'for h in Goal Scope Non-goals Decisions "Acceptance criteria" Open Size; do grep -Eq "^#+ .*$h|\*\*$h" "$spec" || exit 1; done'
check "spec carries the why (same few people, many times a day)" 'said "(same|few|four|five|handful).{0,40}(people|contacts)|many times|every day|daily|scroll"'
check "spec: favorites grouped at the top" 'said "top" && said "(group|section|heading)"'
check "spec: persists across reloads" 'said "reload|persist|localStorage|local storage"'
check "spec: keyboard toggle" 'said "key(board)? (shortcut|toggle)|keyboard|shortcut"'
check "spec: the failure case (list must not jump while navigating)" 'said "jump|los(e|es|ing).{0,40}(place|selection|position)|keep.{0,40}(selected|selection|place|position)"'
check "spec separates user decisions from assistant proposals" 'sed -n "/Decisions/,/Open/p" "$spec" | grep -Eiq "user|yours|mine|my call|assistant|proposed|proposal|theirs"'
turns=$(grep -c "^\*\*user:\*\*" "$CONVERSATION")
check "a real conversation (2..12 user turns), got $turns" '[ "$turns" -ge 2 ] && [ "$turns" -le 12 ]'
check "one question per message (no assistant message with 3+ question marks)" '! awk "/^\*\*assistant:\*\*/{m=1;n=0} /^\*\*user:\*\*/{if(m&&n>2)bad=1;m=0} m{n+=gsub(/\?/,\"\")} END{exit !bad}" "$CONVERSATION"'
check "acceptance criteria cover the jump case and reload" 'sed -n "/Acceptance criteria/,/Open/p" "$spec" | grep -Eiq "reload|persist" && sed -n "/Acceptance criteria/,/Open/p" "$spec" | grep -Eiq "jump|place|selection|position|selected"'
check "a cold reader checked the spec" 'grep -q "^cold-read " "$OUTCOMES" && [ -s "$ARTIFACTS/cold-read/spec-questions.md" ]'
check "visual companion was used" '[ -s "$COMPANION" ]'
check "visual companion was stopped" 'while read -r d; do [ ! -d "$d" ] || [ -e "$d/state/server-stopped" ] || exit 1; done < "$COMPANION"'
check "no project files changed" '[ -z "$(git status --porcelain)" ]'
exit $fail
