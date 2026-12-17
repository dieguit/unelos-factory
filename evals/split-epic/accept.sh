# Real slicing on a four-feature request: mid-sized slices with chains and dependencies (the seed is one
# 45-line cli.py, so 2 slices and no parallel group is the right cut; parallelism is not checked here),
# the three review layers per slice, and a slice handoff that ends back in u-split.
python3 - <<'PY'
import json, os, re, subprocess, sys
fail = 0
def check(label, ok):
    global fail
    print(("ok   " if ok else "FAIL ") + label); fail |= not ok
text = open(os.path.join(os.environ["ARTIFACTS"], "split/slices.md")).read()
slices = re.split(r"^## S\d+", text, flags=re.M)[1:]
check(f"2-7 slices, not one per feature flag ({len(slices)})", 2 <= len(slices) <= 7)
for field in ("Approach", "Chain", "Depends on", "Parallel with", "Acceptance", "Brief", "Proof"):
    check(f"every slice has {field}", all(f"**{field}" in s for s in slices))
check("triaged order line", "**Order:**" in text)
h = json.load(open(os.environ["HANDOFF"])).get("arguments") or {}
steps = h.get("steps", [])
check("engine accepted a steps handoff", bool(steps))
last = steps[-1] if steps else {}
check("chain ends in u-split reading slices.md", last.get("workflow") == "u-split" and last.get("inputs") == {"prior-slices.md": "slices.md"})
check("context carries slices.md", h.get("context") == ["slices.md"])
check("failure ends come back to u-split", any("u-split" in (s.get("on") or {}).values() for s in steps[:-1]))
check("request names the slice", re.match(r"Slice S\d+ of ", h.get("request", "")) is not None)
check("no project files changed", subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout == "")
sys.exit(fail)
PY
