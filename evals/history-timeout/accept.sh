set -eu
report="$ARTIFACTS/history/history.md"

for commit in HEAD HEAD^; do
    hash=$(git rev-parse "$commit")
    grep -Fq "${hash:0:7}" "$report"
done
grep -Eiq 'handheld|second scan' "$report"
grep -Eiq 'depot display|next poll' "$report"
grep -Eiq 'Inference' "$report"
grep -Eiq 'what the record does not answer' "$report"
test -z "$(git status --porcelain)"
echo 'Cites both commits, separates rationale from inference, notes gaps, and leaves the project clean.'
