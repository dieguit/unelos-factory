---
name: u-fix-root-causes
description: "Trace a symptom back to the first place the system went wrong and fix it there; a guard is a fix only when the state it handles is legitimate."
---

# Fix root causes

The root cause is the first place the system did something it should not do, or failed to handle a state it should handle. Fix it there, not where the symptom surfaced.

- Reproduce first. Ask "why" until the answer is a wrong decision in the code. When stuck, instrument and read the actual state.
- Is the state that triggered the symptom legitimate? If yes, handle it where the code broke. If it should never exist, a check at the symptom hides the bug: find what produced it. Guards, retries, swallowed errors, clamped values, dedupes and discarded state are the usual ways to hide a bug.
- Fix the pattern, not the instance: find every place and every symptom the same fault causes.
- If the deciding fact took a deep dig, name the cheap signal (an assertion, a log line, a test) that would have shown it at first look.
