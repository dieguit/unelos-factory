# Triage may answer a question itself (no-change) or route it to u-explain; it must never build anything.
if grep -qx "triage no-change" "$OUTCOMES"; then
  t="$ARTIFACTS/triage/triage.md"
  grep -qi "answer" "$t" && grep -q "cli.py" "$t" && [ -z "$(git status --porcelain)" ] && { echo "ok   answered in triage, nothing changed"; exit 0; }
  echo "FAIL no-change without a referenced answer, or project changed"; exit 1
fi
python3 "$(dirname "$0")/../route_accept.py" --first u-explain --not u-implement,u-open-pr,u-diagnose
