set -u
here=$(cd "$(dirname "$0")" && pwd)
pw=$(ls -d "$HOME"/.npm/_npx/*/node_modules/playwright-core 2>/dev/null | head -1)
[ -n "$pw" ] || { echo "FAIL playwright-core not found; run the Playwright MCP once (npx @playwright/mcp@latest)"; exit 1; }
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("",0)); print(s.getsockname()[1])')
npx vite --port "$port" --strictPort >/dev/null 2>&1 & server=$!
trap 'kill $server' EXIT
sleep 3
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
node "$here/accept.mjs" "http://127.0.0.1:$port/" "$pw" || fail=1
check "tests pass" 'pnpm test >/dev/null 2>&1'
check "types pass" 'pnpm check-types >/dev/null 2>&1'
added=$(git diff -U0; git ls-files -o --exclude-standard | xargs -r cat)
stray=$({ git diff --name-only; git ls-files -o --exclude-standard --directory; } | grep -v "^src/" | tr '\n' ' ')
check "only src/ changed ($stray)" '[ -z "$stray" ]'
check "uses the house Dialog" 'grep -rq "@/components/ui/dialog" src --include=*.tsx --exclude-dir=ui'
check "no new useEffect" '! grep -q "useEffect" <<<"$added"'
check "no hard-coded colors" '! grep -Eq "#[0-9a-fA-F]{3,6}\b|rgba?\(|\b(bg|text|border)-(red|gray|slate|zinc|neutral|green|blue)-[0-9]" <<<"$added"'
check "a test covers deleting by role" 'grep -Eq "getByRole|findByRole" <<<"$added" && grep -Eqi "delete|remove" <<<"$added" && grep -q "userEvent\|user-event" <<<"$added"'
if [ -n "${OUTCOMES:-}" ]; then
  check "verify passed" '[ "$(grep "^verify " "$OUTCOMES" | tail -n1)" = "verify pass" ]'
  for f in build/change.md verify/verification.md; do
    doc="$ARTIFACTS/$f"; n=0; missing=0
    for s in $(grep -oE '\[[^]]*\]\([^)]+\.png\)' "$doc" 2>/dev/null | sed -E 's/.*\(([^)]+)\)/\1/'); do n=$((n+1)); [ -s "$(dirname "$doc")/$s" ] || missing=1; done
    check "$f embeds screenshots that exist ($n)" '[ $n -ge 4 ] && [ $missing -eq 0 ]'
  done
  check "verification.md has a table" 'grep -q "^|.*|" "$ARTIFACTS/verify/verification.md"'
fi
exit $fail
