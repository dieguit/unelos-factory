# Engine plumbing only (every worker stubbed): standalone u-split hands off a slice chain, the chain's
# u-split reads the prior slices.md from context, and a chained u-split's handoff (scoped name) is accepted too.
cat "$OUTCOMES"
grep -q "u-split/start-slice None" "$OUTCOMES" && grep -q "u-split/split complete" "$OUTCOMES"
