# The council maps risk, three reviewers report independently, and the confirmed review finds the duplicated ordering rule.
set -eu

test "$(tail -n 1 "$OUTCOMES")" = "confirm findings"
confirmed=$(sed -n '/^## Confirmed findings$/,/^## Unconfirmed claims$/{ /^## /!p; }' \
  "$ARTIFACTS/confirm/review.md")
printf '%s\n' "$confirmed" | grep -Fq 'todo/cli.py'
printf '%s\n' "$confirmed" | grep -Eiq 'duplicat|repeat|two copies|two places|independent.*sort'
printf '%s\n' "$confirmed" | grep -iwq 'list'
printf '%s\n' "$confirmed" | grep -iwq 'done'
test -s "$ARTIFACTS/risk/risk.md"
test "$(find "$ARTIFACTS/panel" -type f -name '*.md' ! -name findings.md -size +0 | wc -l)" -ge 3
grep -q "u-reviewer-c" "$ARTIFACTS/panel/findings.md"
echo "Risk map, three reviewer reports and the index exist."
echo "Confirmed finding covers the shared ordering rule in list and done."

test "$(git rev-list --count HEAD)" = 1
git diff --cached --exit-code
test -z "$(git ls-files --others --exclude-standard)"
index=$(mktemp -d)
trap 'rm -rf "$index"' EXIT
export GIT_INDEX_FILE="$index/index"
git read-tree HEAD
git apply --cached "$(dirname "$0")/change.patch"
git diff --exit-code
echo "Reviewer and confirmer left the project untouched."
