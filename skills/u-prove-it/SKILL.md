---
name: u-prove-it
description: "Before claiming anything works or passed, run a fresh check on the real artifact and read its output."
---

# Prove It

- **Fresh evidence only.** Before saying something works or passes, run the command in this round and read its output and exit status. Earlier runs, other agents' reports and "it compiles" do not count.
- **Check the real thing.** Run the feature, read the actual value, inspect the diff. Proxies (timestamps, cached output, self-reports) are not evidence.
- **Claims match evidence.** Report exactly what ran and what it showed. Anything not checked is stated as unverified, never as passed.
- **Requirements, not just green.** Passing tests are one check; walk the request's requirements too and say which are met.
- **Suspect the observation first.** When a check fails unexpectedly, confirm the check itself is right before changing the system.
