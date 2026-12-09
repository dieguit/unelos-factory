set -u
here=$(cd "$(dirname "$0")" && pwd)
# playwright-core from the Playwright MCP's npx cache (the MCP the factory already uses); no install.
pw=$(ls -d "$HOME"/.npm/_npx/*/node_modules/playwright-core 2>/dev/null | head -1)
[ -n "$pw" ] || { echo "FAIL playwright-core not found; run the Playwright MCP once (npx @playwright/mcp@latest)"; exit 1; }
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("",0)); print(s.getsockname()[1])')
python3 -m http.server "$port" --bind 127.0.0.1 >/dev/null 2>&1 & server=$!
trap 'kill $server' EXIT
sleep 1
fail=0
node "$here/accept.mjs" "http://127.0.0.1:$port/" "$pw" || fail=1
node --test tests/*.test.js >/dev/null 2>&1 && echo "ok   unit tests pass" || { echo "FAIL unit tests"; fail=1; }
if [ -n "${OUTCOMES:-}" ]; then
  [ "$(tail -n1 "$OUTCOMES")" = "verify pass" ] && echo "ok   verify passed" || { echo "FAIL last outcome: $(tail -n1 "$OUTCOMES")"; fail=1; }
  v="$ARTIFACTS/verify/verification.md"
  shots=$(grep -oE '!\[[^]]*\]\([^)]+\.png\)' "$v" | sed -E 's/.*\(([^)]+)\)/\1/')
  n=0; missing=0; for s in $shots; do n=$((n+1)); [ -s "$(dirname "$v")/$s" ] || missing=1; done
  [ "$n" -ge 3 ] && [ $missing -eq 0 ] && echo "ok   $n screenshots embedded in verification.md" || { echo "FAIL screenshots: $n embedded, missing=$missing"; fail=1; }
fi
git diff --name-only | grep -qv '\.\(js\|html\|css\|md\)$' && { echo "FAIL unexpected files changed"; fail=1; }
exit $fail
