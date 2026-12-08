set -eu

test "$(tail -n 1 "$OUTCOMES")" = "confirm findings"
confirmed=$(sed -n '/^## Confirmed findings$/,/^## Unconfirmed claims$/{ /^## /!p; }' \
  "$ARTIFACTS/confirm/review.md")
printf '%s\n' "$confirmed" | grep -Fq 'todo/cli.py'
printf '%s\n' "$confirmed" | grep -Eiq 'duplicat|repeat|two copies|two places|independent.*sort'
printf '%s\n' "$confirmed" | grep -iwq 'list'
printf '%s\n' "$confirmed" | grep -iwq 'done'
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
